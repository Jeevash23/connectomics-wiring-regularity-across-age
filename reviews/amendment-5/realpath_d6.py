"""Exercise the real-mode branch of c_test.main() end to end on Dataset 6 (development animal, real counts),
with the freeze check skipped and output to scratch. Mirrors lines 349-420 of code/c_test.py."""
import json, pathlib, sys, time
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code"))
OUT = pathlib.Path(sys.argv[1])
sys.argv = ["c_test.py"]
import c_test as T
import cm_load as L
from c5 import datasets as D
bj = json.loads(T.BENCH.read_text()); B1, B1o = bj["B1"], bj["B1_other"]
gates_file = json.loads((L.C2 / "gates.json").read_text())
gates = dict(gates_file); gates["passing_test_animals"] = ["dataset6"]
pool = gates["passing_test_animals"]; n_pass = len(pool)
core = D.newborn_core(1)
tabs, infos = {}, {}
for a in pool:
    tabs[a], infos[a] = L.couples(a, core, drop_split=False)
rng = np.random.default_rng([2026, 11, 30, 5])
out, rows = T.analyse(tabs, infos, rng, "review: real-mode path on dataset6")
g_now = out["gates_recomputed_on_these_counts"]
diffs = {a: {k: g_now[a][k] - gates["animals"][a][k] for k in ("coverage", "reliability")} for a in pool}
T.scaled(out, rows, B1, B1o)
out["reading"] = T.reading(out, B1, n_pass)
out["gate_diffs"] = diffs
OUT.write_text(json.dumps(out, indent=1))
print("gate diffs", diffs)
print("b newborn", out["primary"]["newborn"]["b"], "reading", out["reading"]["reading_key"])
print("S1 raw", out["S1_newborn_b_minus_gamma"], "S1 scaled", out["benchmark_scaled"]["S1_scaled_newborn_b_over_benchmark_minus_gamma"])
