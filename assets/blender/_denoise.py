"""ざらつき取り（aptのBlenderにはデノイザーが無いため）。 pip install oidn → python3 _denoise.py 元.png 先.png"""
import sys, numpy as np, oidn
from PIL import Image


def run(img):
    img = np.ascontiguousarray(img ** 2.2, np.float32); out = np.zeros_like(img); h, w = img.shape[:2]
    d = oidn.NewDevice(); oidn.CommitDevice(d); f = oidn.NewFilter(d, "RT")
    oidn.SetSharedFilterImage(f, "color", img, oidn.FORMAT_FLOAT3, w, h); oidn.SetSharedFilterImage(f, "output", out, oidn.FORMAT_FLOAT3, w, h)
    oidn.CommitFilter(f); oidn.ExecuteFilter(f)
    if err := oidn.GetDeviceError(d): print("oidn", err)
    oidn.ReleaseFilter(f); oidn.ReleaseDevice(d); return np.clip(out, 0, 1) ** (1 / 2.2)


a = np.asarray(Image.open(sys.argv[1]).convert("RGBA"), np.float32) / 255
al = run(np.repeat(a[..., 3:], 3, 2))[..., :1]; rgb = run(a[..., :3] * a[..., 3:])
al[al < .01] = 0
o = np.concatenate([np.clip(rgb / np.maximum(al, 1e-3), 0, 1) * (al > 0), al], 2)
Image.fromarray((o * 255 + .5).astype(np.uint8), "RGBA").save(sys.argv[2], optimize=True)
