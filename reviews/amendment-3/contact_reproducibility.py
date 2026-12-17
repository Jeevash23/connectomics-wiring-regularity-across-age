"""Contact-only check. For the couples of Dataset 6 (the look animal), is the left-right contact share c
reproducible in the contact tables of the other animals? No synapse count of any animal other than Dataset 6
enters (Dataset 6 counts are used only to select its couples). This bears on whether another animal's contact
could serve as an instrument for measurement error.

  .venv/bin/python -I -B contact_reproducibility.py
"""
import sys, pathlib, json
sys.dont_write_bytecode = True
STUDY = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDY / "code"))
sys.argv = [sys.argv[0], "--only", "dataset6"]
import numpy as np, pandas as pd
import k_test as K
from c5 import datasets as D, worm as W

core = D.newborn_core(1)
t, _ = K.load("dataset6", core, np.random.default_rng(0))
cells = set(t["pre"]) | set(t["post"])
info = D._info(cells | {c[:-1] + ("R" if c.endswith("L") else "L") for c in cells if c[-1] in "LR"})
out = {}
for k in (1, 2, 3, 4, 5, 8):
    C = pd.read_csv(STUDY / f"data/raw/witvliet2021-contact/Dataset{k}_adjacency.csv", index_col=0)
    C.index = C.index.astype(str); C.columns = [str(c) for c in C.columns]
    def ar(i, j):
        return float(C.loc[i, j]) if i in C.index and j in C.columns else np.nan
    b1 = np.array([ar(p, q) for p, q in zip(t["pre"], t["post"])])
    b2 = np.array([ar(W.mirror(p, info), W.mirror(q, info)) for p, q in zip(t["pre"], t["post"])])
    ok = np.isfinite(b1) & np.isfinite(b2) & (b1 > 0) & (b2 > 0)
    r = {}
    for g, m in (("newborn", t["core"].values), ("other", ~t["core"].values)):
        mm = m & ok
        lr6 = np.log(t["a1"].values[mm] / t["a2"].values[mm]); lrk = np.log(b1[mm] / b2[mm])
        tot6 = np.log(t["area"].values[mm]); totk = np.log(b1[mm] + b2[mm])
        r[g] = {"couples": int(mm.sum()), "corr_log_ratio": round(float(np.corrcoef(lr6, lrk)[0, 1]), 3),
                "corr_log_total_area": round(float(np.corrcoef(tot6, totk)[0, 1]), 3)}
    out[f"dataset6_vs_dataset{k}"] = r
print(json.dumps(out, indent=1))
(pathlib.Path(__file__).parent / "contact_reproducibility.json").write_text(json.dumps(out, indent=1))
