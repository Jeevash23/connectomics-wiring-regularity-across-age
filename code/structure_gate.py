"""Structure gate. Checks that every loader reads its files as intended WITHOUT computing any result.

Saves only structural facts: numbers of cells, of left-right pairs, of connections and synapses read,
and numbers of couples by group. For the dauer file it checks the cell index against the eight
discovery animals that sit in the same workbook. No statistic of a split is computed here.

  python -I code/structure_gate.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5 import worm as W  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]


def facts(edges, core):
    names = {c for k in edges for c in k}
    info = D._info(names)
    kept = {k: v for k, v in edges.items() if k[0] in info and k[1] in info}
    cells = {c for k in kept for c in k}
    paired = sum(1 for c in cells if W.mirror(c, info) != c and W.mirror(c, info) in cells)
    t = D.left_right_table(edges, core)
    u = t[~t["shared_cell"]]
    n = u["x"] + u["y"]
    return {"names_in_file": len(names), "neurons_kept": len(cells), "neurons_with_partner_present": paired,
            "connections": len(kept), "synapses": int(sum(kept.values())),
            "couples_core_total_at_least_2": int(((n >= 2) & u["core"]).sum()), "couples_new_total_at_least_2": int(((n >= 2) & ~u["core"]).sum()),
            "couples_core_on_both_sides_total_at_least_2": int(((n >= 2) & u["core_both"]).sum()),
            "core_couples_of_the_newborn_found": int(u["core"].sum()), "core_couples_in_the_newborn": len(core["any_side"]),
            "dropped_examples": sorted(c for c in names if c not in info)[:8]}


def main():
    core = D.newborn_core(1)
    out = {name: facts(load(), core) for name, load in D.TEST_ANIMALS.items()}
    ok = True
    out["dauer_index_check"] = {}
    for k in range(1, 9):
        a, b = D.edges_yim_sheet(f"dataset{k}"), D.edges_witvliet(k)
        info = D._info({c for e in (a, b) for kk in e for c in kk})
        a = {kk: v for kk, v in a.items() if kk[0] in info and kk[1] in info}
        b = {kk: v for kk, v in b.items() if kk[0] in info and kk[1] in info}
        same = sum(1 for kk in a if b.get(kk) == a[kk])
        out["dauer_index_check"][f"dataset{k}"] = {"connections_workbook": len(a), "connections_authors_list": len(b), "identical_connections": same}
        ok &= same == len(a) == len(b)
    for name in D.TEST_ANIMALS:
        ok &= out[name]["neurons_kept"] >= 150 and out[name]["neurons_with_partner_present"] >= 140
    out["pass"] = bool(ok)
    (ROOT / "results/structure_gate.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, json.dumps(v)[:520])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
