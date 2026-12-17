"""Pilot check of one detector block per animal: do the detector's output, the hand marks and the cell
segmentation line up? Voxel agreement only. No count of any connection, nothing about left and right.

  python -I code/x_pilot_check.py dataset3 96 [folder]
"""
import json
import pathlib
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5x import animals as AN  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main():
    name, z = sys.argv[1], int(sys.argv[2])
    a = AN.ANIMALS[name]
    folder = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else AN.folder(ROOT, a)
    with np.load(folder / f"z{z:03d}.npz") as f:
        prob, seg, lab = f["prob"], f["seg"], f["lab"]
    hot, mark = prob >= 128, lab > 0
    r = max(1, a["bin"])
    near_mark = ndimage.binary_dilation(mark, structure=np.ones((2 * r + 1, 2 * r + 1, 1), bool))
    out = {"animal": name, "z": z, "shape": list(prob.shape), "hot_voxels": int(hot.sum()), "hand_marked_voxels": int(mark.sum()),
           "hand_marks": int(len(np.unique(lab)) - 1), "cells": int(len(np.unique(seg)) - 1),
           "share_of_block_inside_a_cell": float((seg > 0).mean()),
           "share_of_hand_marked_voxels_inside_a_cell": float((seg[mark] > 0).mean()) if mark.any() else None,
           "share_of_hot_voxels_near_a_mark": float(near_mark[hot].mean()) if hot.any() else None,
           "share_of_marked_voxels_that_are_hot": float(hot[mark].mean()) if mark.any() else None}
    # marks found at all: a mark counts as found when any hot voxel lies within r voxels of it in the plane
    near_hot = ndimage.binary_dilation(hot, structure=np.ones((2 * r + 1, 2 * r + 1, 1), bool))
    ids = np.unique(lab[mark])
    found = np.unique(lab[mark & near_hot])
    out["share_of_hand_marks_touched"] = float(len(found) / max(len(ids), 1))
    # does shifting one volume against the other improve the overlap? (a sign of volumes that do not line up)
    best = {}
    step = 8
    base = int((hot & near_mark).sum())
    for dx in (-3, -2, -1, 0, 1, 2, 3):
        for dy in (-3, -2, -1, 0, 1, 2, 3):
            sh = np.roll(np.roll(near_mark, dx * step, axis=0), dy * step, axis=1)
            best[(dx * step, dy * step)] = int((hot & sh).sum())
    top = max(best, key=best.get)
    out["overlap_at_no_shift"] = base
    out["best_shift_in_voxels"] = list(top)
    out["overlap_at_best_shift"] = best[top]
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
