"""The author's own check, on Dataset 6 only, of two facts the review of Amendment 3 rests on."""
import json, pathlib, sys
import numpy as np
CODE = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(CODE))
import k_test as K
from c5 import datasets as D
rng = np.random.default_rng(3)
t, _ = K.load("dataset6", D.newborn_core(1), rng)
for g, name in ((True, "newborn"), (False, "other")):
    s = t[t["core"] == g]
    two = s[(s["x"] >= 1) & (s["y"] >= 1)]
    a, b = K.stats(s, rng), K.stats(two, rng)
    lt, la = np.log(s["n"].values), np.log(s["area"].values)
    gamma = np.polyfit(la, lt, 1)[0]
    print(f"{name}: all couples n {a['n_couples']} b {a['slope_b']:.2f} ({a['slope_interval'][0]:.2f} to {a['slope_interval'][1]:.2f}) | share with an empty copy {1 - len(two)/len(s):.2f} | two-sided n {b['n_couples']} b {b['slope_b']:.2f} ({b['slope_interval'][0]:.2f} to {b['slope_interval'][1]:.2f}) D {b['dispersion_equal_split']:.2f} | slope of log total on log area across couples {gamma:.2f}")
