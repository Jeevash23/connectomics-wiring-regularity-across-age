"""Check of the one-line correction to code/c5x/found.py. Prints no statistic of a new animal.

1. Dataset 6 (already seen, post hoc): the corrected code must give exactly the saved output.
2. Datasets 2, 3, 4 and 5: the corrected code must run on the real marks. The flags that say which marks
   the detector found are shuffled among the marks first, and no dispersion is printed.
"""
import json
import pathlib
import sys
import time

CODE = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(CODE))
import numpy as np  # noqa: E402
from c5 import datasets as D  # noqa: E402
from c5x import found as F  # noqa: E402
from c5x import vol as V  # noqa: E402

ROOT = V.ROOT
t0 = time.time()
core = D.newborn_core(1)

rng = np.random.default_rng([2026, 11, 29, 5])
cal = json.loads((ROOT / "results/machine/calibration.json").read_text())
marks = F.marks_of(V.Animal("dataset6"), cal)
res = F.analyse({"dataset6": marks}, core, rng)["each"]["dataset6"]
saved = json.loads((ROOT / "results/posthoc/found_marks_dataset6.json").read_text())
same = all(json.dumps(res[k]) == json.dumps(saved[k]) for k in res)
print("dataset6: corrected code gives exactly the saved output:", same, "| keys compared", len(res), "|", round(time.time() - t0), "s", flush=True)

rng = np.random.default_rng(7)
animals = {}
for name in ("dataset2", "dataset3", "dataset4", "dataset5"):
    cal = json.loads((ROOT / f"results/machine2/calibration_{name}.json").read_text())
    marks = F.marks_of(V.Animal(name), cal)
    flags = np.array([m["found"] for m in marks])[rng.permutation(len(marks))]
    for m, f in zip(marks, flags):
        m["found"] = bool(f)
    in_a_connection = {m["pre"] for m in marks if m["posts"]} | {q for m in marks for q in m["posts"]}
    alone = sorted({m["pre"] for m in marks} - in_a_connection)
    print(name, "| marks", len(marks), "| cells with marks and no partner at all:", alone, "|", round(time.time() - t0), "s", flush=True)
    animals[name] = marks
res = F.analyse(animals, core, rng, n_sim=40)
json.dumps(res)
print("analyse ran on the four animals with shuffled flags | top keys", sorted(res), "| pooled keys", sorted(res["pooled"]),
      "| models", sorted(res["pooled"]["blind_detector"]), "|", round(time.time() - t0), "s", flush=True)
