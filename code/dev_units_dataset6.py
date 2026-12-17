"""Development on Dataset 6, after its test. Post hoc and descriptive.

The hand marks the detector finds keep their regularity (results/posthoc/found_marks_dataset6.json), yet
the machine's own synapses at the same places do not. This script asks where the regularity is lost:
in how the machine cuts what it sees into units, or in how partners are called for those units.

  python -I code/dev_units_dataset6.py

Writes results/posthoc/dev_units_dataset6.json.
"""
import json
import pathlib
import sys
import time
from collections import Counter

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5 import measure as M  # noqa: E402
from c5x import found as F  # noqa: E402
from c5x import vol as V  # noqa: E402

ROOT = V.ROOT


def disp(edges, core):
    t = D.left_right_table(dict(edges), core)
    u = t[~t["shared_cell"] & t["core"]]
    x, y = u["x"].values.astype(float), u["y"].values.astype(float)
    n = x + y
    s = n >= 2
    if s.sum() < 20:
        return {"couples": int(s.sum())}
    p = M.share(x[s], n[s])
    return {"dispersion": M.dispersion(x[s], n[s], p), "couples": int(s.sum()), "synapses": float(n[s].sum())}


def main():
    t0 = time.time()
    cal = json.loads((ROOT / "results/machine/calibration.json").read_text())
    an = V.Animal("dataset6")
    a = an.a
    core = D.newborn_core(1)
    marks = F.marks_of(an, cal)
    by_id = {m["id"]: m for m in marks}

    thr, size = cal["detector_settings_chosen"]["threshold"], cal["detector_settings_chosen"]["minimum_size"]
    k, f = cal["partner_rule_chosen"]["k"], cal["partner_rule_chosen"]["f"]
    names = {int(s): n for s, n in cal["names"].items()}
    neurons = set(D._info(set(names.values())).keys())
    hx, hy, hz, hv, hseg = an.sparse_voxels("lab", lambda q: q > 0)
    look = V.HandLookup(hx, hy, hz, hv, a["bin"])
    px, py, pz, pv, pseg = an.sparse_voxels("prob", lambda q: q >= int(round(thr * 255)))
    order, starts, ends = V.group_slices(an.components(px, py, pz))
    groups = [order[s:e] for s, e in zip(starts, ends) if e - s >= size]
    groups.sort(key=lambda sel: int(pz[sel].min()))
    objs = []
    for sel in groups:
        pre = V.mode_nonzero(pseg[sel])
        if pre not in names or names[pre] not in neurons:
            continue
        sh = an.shell_shares(px[sel], py[sel], pz[sel], pre, k)
        posts = {names[s] for s, v in sh.items() if v >= f and s in names and names[s] in neurons}
        posts.discard(names[pre])
        objs.append({"pre": names[pre], "posts": sorted(posts), "n": int(len(sel)), "marks": sorted(look.touched(px[sel], py[sel], pz[sel])),
                     "sections": int(pz[sel].max() - pz[sel].min() + 1)})

    out = {"label": "Development on Dataset 6 after its test. Post hoc. Where is the regularity lost?"}
    # how many machine synapses per hand mark, and hand marks per machine synapse
    per_mark = Counter()
    for o in objs:
        for v in o["marks"]:
            if v in by_id:
                per_mark[v] += 1
    out["machine_synapses_per_found_hand_mark"] = dict(sorted(Counter(min(c, 4) for c in per_mark.values()).items()))
    out["hand_marks_per_machine_synapse"] = dict(sorted(Counter(min(len([v for v in o["marks"] if v in by_id]), 4) for o in objs).items()))
    out["machine_synapses_in_named_neurons"] = len(objs)
    out["hand_marks_in_the_control"] = len(marks)
    out["hand_marks_touched_by_a_named_machine_synapse"] = len(per_mark)
    out["partners_per_hand_mark"] = float(np.mean([len(m["posts"]) for m in marks]))
    out["partners_per_machine_synapse"] = float(np.mean([len(o["posts"]) for o in objs]))
    out["partners_per_machine_synapse_on_one_mark"] = float(np.mean([len(o["posts"]) for o in objs if len(o["marks"]) == 1]))
    out["sections_spanned_by_a_machine_synapse_mean"] = float(np.mean([o["sections"] for o in objs]))
    same_pre = [o["pre"] == by_id[v]["pre"] for o in objs for v in o["marks"] if v in by_id]
    out["share_of_touches_with_the_same_presynaptic_cell"] = float(np.mean(same_pre))

    # the steps from hand marks to machine synapses
    e_all = Counter((m["pre"], q) for m in marks for q in m["posts"])
    touched = set(per_mark)
    e_found = Counter((m["pre"], q) for m in marks if m["id"] in touched for q in m["posts"])
    # hand units, machine partners: one count per found mark and partner, partners from the machine synapses that touch it
    mp = {}
    for o in objs:
        for v in o["marks"]:
            if v in by_id:
                mp.setdefault(v, set()).update(o["posts"])
    e_hand_units_machine_partners = Counter((by_id[v]["pre"], q) for v, ps in mp.items() for q in ps if q != by_id[v]["pre"])
    # machine units, hand partners: one count per machine synapse on a mark, partners from the hand marks it touches
    e_machine_units_hand_partners = Counter()
    for o in objs:
        ps = set()
        for v in o["marks"]:
            if v in by_id:
                ps.update(by_id[v]["posts"])
        ps.discard(o["pre"])
        for q in ps:
            e_machine_units_hand_partners[(o["pre"], q)] += 1
    e_machine_on = Counter((o["pre"], q) for o in objs if any(v in by_id for v in o["marks"]) for q in o["posts"])
    e_machine_on_any = Counter((o["pre"], q) for o in objs if o["marks"] for q in o["posts"])
    e_machine = Counter((o["pre"], q) for o in objs for q in o["posts"])
    out["steps"] = {"1 all hand marks, hand units, partners from the hand mark": disp(e_all, core),
                    "2 found hand marks, hand units, partners from the hand mark": disp(e_found, core),
                    "3 found hand marks, hand units, partners from the machine synapses": disp(e_hand_units_machine_partners, core),
                    "4 machine synapses on a mark, machine units, partners from the hand marks": disp(e_machine_units_hand_partners, core),
                    "5 machine synapses on a control mark, machine units, machine partners": disp(e_machine_on, core),
                    "6 machine synapses on any mark (as in the test)": disp(e_machine_on_any, core),
                    "7 all machine synapses (as in the test)": disp(e_machine, core)}
    out["seconds"] = round(time.time() - t0, 1)
    (ROOT / "results/posthoc/dev_units_dataset6.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
