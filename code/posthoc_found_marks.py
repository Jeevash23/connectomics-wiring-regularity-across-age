"""Post hoc, Dataset 6, after the test of Amendment 1. Written before it was run.

Question. The machine synapses that touch a hand mark gave 0.91 for the newborn's connections, where
the hand marks themselves give 0.46 through the same naming and partner steps. If the detector found
hand marks blindly, the found marks should keep much of that regularity (about 0.64). Do the marks the
detector finds keep it, and if not, can uneven image quality or synapse size explain the loss?

What is computed. The dispersion of the newborn's connections from the hand marks the detector finds,
and what four models of a blind detector would give for the same marks (code/c5x/found.py).

Reading, fixed before the run.
- Found marks inside the uniform range. The detector's choice of marks is not the cause. The loss comes
  from how the machine cuts synapses into units and calls partners.
- Above the uniform range and inside the range by region, by size or by both. The detector's misses are
  uneven across the image or across sizes, enough to hide a real regularity. The machine test is then
  weaker than its benchmark assumed, and its reading loses weight.
- Above every range. The marks the detector misses are the ones that make left and right alike, beyond
  what region and size explain. That is what regularity made by hand predicts, though an unknown habit
  of the detector could do the same.

  python -I code/posthoc_found_marks.py
"""
import json
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5x import found as F  # noqa: E402
from c5x import vol as V  # noqa: E402

ROOT = V.ROOT


def main():
    dest = ROOT / "results/posthoc/found_marks_dataset6.json"
    if dest.exists():
        sys.exit(f"{dest} exists")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 29, 5])
    cal = json.loads((ROOT / "results/machine/calibration.json").read_text())
    marks = F.marks_of(V.Animal("dataset6"), cal)
    res = F.analyse({"dataset6": marks}, D.newborn_core(1), rng)["each"]["dataset6"]
    test = json.loads((ROOT / "results/machine/test.json").read_text())
    out = {"label": "Post hoc. Dataset 6. Do the hand marks the detector finds keep the regularity of the hand counts?",
           "from_the_test": {"control": test["control_hand_synapses_machine_naming_and_partners"]["core"]["dispersion"],
                             "machine_touching_a_hand_mark": test["machine_touching_a_hand_mark"]["core"]["dispersion"],
                             "machine": test["machine"]["core"]["dispersion"]},
           **res, "seconds": round(time.time() - t0, 1), "run_at": time.strftime("%Y-%m-%d %H:%M:%S %z")}
    dest.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
