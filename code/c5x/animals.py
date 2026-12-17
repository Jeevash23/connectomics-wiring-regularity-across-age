"""Machine scoring repeated on further hand-scored worms: the animals and their public volumes.

Every animal here is one of the eight of Witvliet et al. 2021 whose images, cell segmentation and
hand-marked synapse volume are public. The block of each animal is the smallest set of whole storage
chunks that holds every hand-marked synapse (found from the coarsest copy of the hand-mark volume,
which gives places only). Dataset 6 is listed with the block of Amendment 1, so that this code can be
checked against the files of that amendment.

Sizes and distances are fixed in physical units and converted to each animal's voxel grid. The
reference is the grid of Dataset 6 (6.144 nm in the plane, 50 nm sections), on which Amendment 1 set
minimum sizes of 15, 40 and 80 voxels and distances of 6, 10 and 16 voxels.
"""
BUCKET = "https://bossdb-open-data.s3.amazonaws.com/witvliet2020"
REF_NM, REF_SEC = 6.144, 50.0
REF_SIZES, REF_KS, REF_FLOOR, REF_BIN = (15, 40, 80), (6, 10, 16), 15, 3
THRESHOLDS, FS = (0.5, 0.7), (0.1, 0.2, 0.3)


def _a(k, em_key, em_size, em_nm, lab_key, lab_size, lab_nm, sec_nm, x0, y0, ncx, ncy, z0, z1):
    pool = lab_nm / em_nm
    assert abs(pool - round(pool)) < 1e-9
    vox = lab_nm * lab_nm * sec_nm
    ref = REF_NM * REF_NM * REF_SEC
    return {"k": k, "name": f"dataset{k}", "bucket": BUCKET,
            "em": f"Dataset_{k}/em", "em_key": em_key, "em_size": em_size, "em_nm": em_nm,
            "seg": f"Dataset_{k}_Segmentation/segmentation", "lab": f"Dataset_{k}_Segmentation/synapses",
            "lab_key": lab_key, "lab_size": lab_size, "lab_nm": lab_nm, "sec_nm": sec_nm,
            "x0": x0, "y0": y0, "ncx": ncx, "ncy": ncy, "pool": int(round(pool)), "z0": z0, "z1": z1,
            "nx": ncx * 512, "ny": ncy * 512, "zs": list(range(z0, z1, 16)), "half": (z0 + z1) // 2,
            "sizes": [max(1, int(round(s * ref / vox))) for s in REF_SIZES],
            "ks": [max(1, int(round(q * REF_NM / lab_nm))) for q in REF_KS],
            "floor": max(1, int(round(REF_FLOOR * ref / vox))), "bin": max(1, int(round(REF_BIN * REF_NM / lab_nm)))}


ANIMALS = {a["name"]: a for a in (
    _a(2, "1.28_1.28_50.0", [13312, 11008, 368], 1.28, "5.12_5.12_50.0", [4096, 3584, 384], 5.12, 50.0, 512, 512, 4, 4, 16, 272),
    _a(3, "2.0_2.0_30.0", [9216, 10240, 272], 2.0, "4.0_4.0_30.0", [5632, 6144, 288], 4.0, 30.0, 512, 2048, 6, 5, 0, 224),
    _a(4, "2.0_2.0_30.0", [14080, 9216, 304], 2.0, "4.0_4.0_30.0", [7680, 5120, 320], 4.0, 30.0, 2048, 512, 7, 6, 0, 272),
    _a(5, "2.0_2.0_30.0", [13824, 11264, 864], 2.0, "4.0_4.0_30.0", [7680, 6144, 880], 4.0, 30.0, 1536, 512, 7, 8, 128, 768),
    _a(6, "1.536_1.536_50.0", [18176, 17152, 432], 1.536, "6.144_6.144_50.0", [5120, 5120, 448], 6.144, 50.0, 1024, 1024, 5, 5, 0, 320),
    _a(8, "2.0_2.0_30.0", [39936, 22016, 704], 2.0, "8.0_8.0_30.0", [10752, 6144, 720], 8.0, 30.0, 3584, 1536, 9, 6, 0, 640),
)}
NEW = ["dataset2", "dataset3", "dataset4", "dataset5", "dataset8"]


def records_file(root, a):
    sub = "witvliet2021-github" if a["k"] == 6 else "witvliet2021-github-others"
    return root / f"data/raw/{sub}/Dataset{a['k']}_synapses.json"


def folder(root, a):
    return root / ("data/machine/dataset6" if a["k"] == 6 else f"data/machine2/{a['name']}")
