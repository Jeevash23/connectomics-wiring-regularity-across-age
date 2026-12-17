"""Machine scoring of a hand-scored worm, part 1, on rented GPUs (Modal).

The same steps as code/machine_detect.py, run where the images are stored so that the download takes
seconds. One container handles 16 sections of the 5 x 5 block of Witvliet Dataset 6 and sends back
the detector's output, the authors' cell segmentation and the authors' hand-marked synapse volumes on
the 6.144 nm grid. No count of any connection and no left-right statistic is computed.

  MODAL_PROFILE=<profile> modal run code/modal_detect.py --only 0        one run of 16 sections, to check
  MODAL_PROFILE=<profile> modal run code/modal_detect.py                 all twenty

Writes data/machine/dataset6/zNNN.npz. Skips files that exist.
"""
import io
import pathlib

import modal

HERE = pathlib.Path(__file__).resolve().parent.parent
app = modal.App("c5-machine-detect")
image = (modal.Image.debian_slim(python_version="3.11")
         .pip_install("torch==2.5.1", "numpy==1.26.4")
         .add_local_file(str(HERE / "third_party/Cnapse/Cnapse/models/model206000.chkpt"), "/root/model.chkpt"))

CFG = {"bucket": "https://bossdb-open-data.s3.amazonaws.com/witvliet2020",
       "em": "Dataset_6/em", "em_key": "1.536_1.536_50.0", "em_size": [18176, 17152, 432], "em_nm": 1.536,
       "seg": "Dataset_6_Segmentation/segmentation", "lab": "Dataset_6_Segmentation/synapses",
       "lab_key": "6.144_6.144_50.0", "lab_size": [5120, 5120, 448],
       "x0": 1024, "y0": 1024, "ncell": 5, "pool": 4}
ZS = list(range(0, 320, 16))


@app.function(image=image, gpu="T4", cpu=4, memory=10240, timeout=1200, max_containers=10, retries=1)
def detect(z, cfg):
    import gzip
    import time
    import urllib.error
    import urllib.request
    from concurrent.futures import ThreadPoolExecutor

    import numpy as np
    import torch
    import torch.nn as nn
    import torch.nn.functional as F

    t0 = time.time()
    UA = {"User-Agent": "research-data-script/1.0"}

    def fetch(path, key, size, x, y, dtype):
        x1, y1, z1 = min(x + 512, size[0]), min(y + 512, size[1]), min(z + 16, size[2])
        url = f"{cfg['bucket']}/{path}/{key}/{x}-{x1}_{y}-{y1}_{z}-{z1}"
        for attempt in range(6):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                    raw = r.read()
                if raw[:2] == b"\x1f\x8b":
                    raw = gzip.decompress(raw)
                return np.frombuffer(raw, dtype=dtype).reshape((z1 - z, y1 - y, x1 - x)).transpose(2, 1, 0)
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return np.zeros((x1 - x, y1 - y, max(z1 - z, 0)), dtype=dtype)
                time.sleep(2 * (attempt + 1))
            except Exception:
                time.sleep(2 * (attempt + 1))
        raise RuntimeError("could not fetch " + url)

    def block(path, key, size, scale, dtype, threads):
        n = cfg["ncell"] * scale
        jobs = [(i, j) for i in range(n) for j in range(n)]
        out = np.zeros((n * 512, n * 512, 16), dtype=dtype)
        with ThreadPoolExecutor(threads) as ex:
            for (i, j), a in zip(jobs, ex.map(lambda q: fetch(path, key, size, cfg["x0"] * scale + q[0] * 512, cfg["y0"] * scale + q[1] * 512, dtype), jobs)):
                out[i * 512:i * 512 + a.shape[0], j * 512:j * 512 + a.shape[1], :a.shape[2]] = a
        return out

    def conv3(i, o):
        return nn.Conv2d(i, o, 3, 1, 1, bias=True)

    class UpConv2x2(nn.Module):
        def __init__(self, c):
            super().__init__()
            self.conv = nn.Conv2d(c, c // 2, 2, 1, 0, bias=True)

        def forward(self, x):
            return self.conv(F.pad(F.interpolate(x, scale_factor=2, mode="nearest"), (0, 1, 0, 1)))

    class Block(nn.Module):
        def __init__(self, i, o, pool=False, up=False):
            super().__init__()
            if pool:
                self.maxpool = nn.MaxPool2d(2, 2, 0)
            if up:
                self.upconv = UpConv2x2(i)
            self.conv1, self.conv2, self.conv3 = conv3(i, o), conv3(o, o), conv3(o, o)
            self.norm = nn.BatchNorm2d(o, track_running_stats=False)
            self.pool, self.up = pool, up

        def forward(self, x, xv=None):
            if self.pool:
                x = self.maxpool(x)
            if self.up:
                x = torch.cat([x, self.upconv(xv)], dim=1)
            for c in (self.conv1, self.conv2, self.conv3):
                x = F.relu(self.norm(c(x)))
            return x

    class UNet(nn.Module):
        def __init__(self):
            super().__init__()
            fs = [16, 32, 64, 128, 256]
            self.conv_in = Block(1, fs[0])
            self.dconv1, self.dconv2, self.dconv3, self.dconv4 = (Block(fs[k], fs[k + 1], pool=True) for k in range(4))
            self.uconv1, self.uconv2, self.uconv3, self.uconv4 = (Block(fs[4 - k], fs[3 - k], up=True) for k in range(4))
            self.conv_out = conv3(fs[0], 1)

        def forward(self, x):
            x1 = self.conv_in(x)
            x2 = self.dconv1(x1)
            x3 = self.dconv2(x2)
            x4 = self.dconv3(x3)
            x5 = self.dconv4(x4)
            x = self.uconv1(x4, x5)
            x = self.uconv2(x3, x)
            x = self.uconv3(x2, x)
            x = self.uconv4(x1, x)
            return self.conv_out(x)

    dev = torch.device("cuda")
    sd = torch.load("/root/model.chkpt", map_location="cpu", weights_only=True)
    net = UNet()
    net.load_state_dict({k.replace("module.", ""): v for k, v in sd.items()}, strict=True)
    net = net.to(dev).eval()
    PATCH, OVERLAP = 576, 64

    def predict_section(sec):
        h = sec.shape[0]
        t = torch.from_numpy(sec).to(dev).float()[None, None]
        small = int(round(h * cfg["em_nm"] / 2.0))
        t2 = F.interpolate(t, size=(small, small), mode="bilinear", antialias=True, align_corners=False) / 255.0
        del t
        out = torch.zeros((small, small), device=dev)
        step = PATCH - OVERLAP
        pos = sorted(set(list(range(0, small - PATCH + 1, step)) + [small - PATCH]))
        with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16):
            for a in pos:
                for b in pos:
                    p = t2[:, :, a:a + PATCH, b:b + PATCH]
                    if float(p.max()) == 0.0:
                        continue
                    q = torch.sigmoid(net(p))[0, 0].float()
                    out[a:a + PATCH, b:b + PATCH] = torch.maximum(out[a:a + PATCH, b:b + PATCH], q)
        up = F.interpolate(out[None, None], size=(h, h), mode="bilinear", align_corners=False)
        pooled = F.max_pool2d(up, cfg["pool"])[0, 0]
        return (pooled * 255).round().clamp(0, 255).to(torch.uint8).cpu().numpy()

    em = block(cfg["em"], cfg["em_key"], cfg["em_size"], cfg["pool"], "u1", 64)
    t1 = time.time()
    n = cfg["ncell"] * 512
    prob = np.zeros((n, n, 16), np.uint8)
    for k in range(16):
        if z + k >= cfg["em_size"][2] or em[:, :, k].max() == 0:
            continue
        prob[:, :, k] = predict_section(np.ascontiguousarray(em[:, :, k]))
    blank = float((em == 0).mean())
    del em
    t2 = time.time()
    seg = block(cfg["seg"], cfg["lab_key"], cfg["lab_size"], 1, "<u8", 25)
    lab = block(cfg["lab"], cfg["lab_key"], cfg["lab_size"], 1, "<u8", 25)
    assert seg.max() < 2 ** 32 and lab.max() < 2 ** 32
    buf = io.BytesIO()
    np.savez_compressed(buf, prob=prob, seg=seg.astype(np.uint32), lab=lab.astype(np.uint32))
    info = {"z": z, "images_s": round(t1 - t0), "detector_s": round(t2 - t1), "labels_s": round(time.time() - t2), "blank_share": round(blank, 3),
            "voxels_at_half_or_more": int((prob >= 128).sum()), "hand_marked_voxels": int((lab > 0).sum())}
    return buf.getvalue(), info


@app.local_entrypoint()
def main(only: int = -1, out: str = "data/machine/dataset6"):
    dest = HERE / out
    dest.mkdir(parents=True, exist_ok=True)
    zs = [only] if only >= 0 else ZS
    todo = [z for z in zs if not (dest / f"z{z:03d}.npz").exists()]
    print("to do:", todo)
    for data, info in detect.map(todo, kwargs={"cfg": CFG}):
        (dest / f"z{info['z']:03d}.npz").write_bytes(data)
        print(info, flush=True)
    print("done")
