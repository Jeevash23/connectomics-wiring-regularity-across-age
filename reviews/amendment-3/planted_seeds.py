"""The author's 'planted' dry mode (counts redrawn as Binomial(n, c), so no real split is used), repeated over
50 seeds, with the test code's slope (contact centred at 1/2) and with contact centred at its own
n-weighted mean per animal and group. Explains the 0.92 of dry_run_planted.json. Writes only to the scratch folder.

  .venv/bin/python -I -B planted_seeds.py
"""
import sys, pathlib, json
sys.dont_write_bytecode = True
STUDY = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDY / "code"))
sys.argv = [sys.argv[0]]
import numpy as np, pandas as pd
import k_test as K
from c5 import datasets as D

core = D.newborn_core(1)
K.DRY = "planted"

def sl(t, centre):
    x, n, c = t["x"].values.astype(float), t["n"].values.astype(float), t["c"].values.copy()
    num = den = 0.0
    for a in np.unique(t["animal"]):
        m = (t["animal"] == a).values
        f = x[m] / n[m] - x[m].sum() / n[m].sum()
        c0 = (n[m] * c[m]).sum() / n[m].sum() if centre else 0.5
        num += (n[m] * (c[m] - c0) * f).sum(); den += (n[m] * (c[m] - c0) ** 2).sum()
    return num / den

out = {"newborn": {"half": [], "centred": []}, "other": {"half": [], "centred": []}}
for s in range(50):
    rng = np.random.default_rng([99, s])
    t = pd.concat([K.load(a, core, rng)[0] for a in K.TEST], ignore_index=True)
    for g, m in (("newborn", t["core"].values), ("other", ~t["core"].values)):
        out[g]["half"].append(sl(t[m], False)); out[g]["centred"].append(sl(t[m], True))
summ = {g: {k: [round(float(np.mean(v)), 3), round(float(np.std(v)), 3)] for k, v in d.items()} for g, d in out.items()}
summ["note"] = "mean and sd over 50 seeds of the planted slope; truth is 1"
print(json.dumps(summ, indent=1))
(pathlib.Path(__file__).parent / "planted_seeds.json").write_text(json.dumps(summ, indent=1))
