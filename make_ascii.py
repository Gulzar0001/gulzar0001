#!/usr/bin/env python3
"""Regenerates ascii.txt from cut.png — panel-size method: local contrast + edge punch."""
import os
import numpy as np
from PIL import Image, ImageOps, ImageFilter

os.chdir(os.path.dirname(os.path.abspath(__file__)))

COLS = 115
im = Image.open("cut.png").convert("RGBA").crop((380, 10, 1080, 900))
a = np.array(im.split()[3]).astype(float) / 255
g = ImageOps.grayscale(im.convert("RGB"))
arr = np.array(g).astype(float)
blur = np.array(g.filter(ImageFilter.GaussianBlur(22))).astype(float)
arr2 = np.clip(0.5 * arr + 0.5 * (128 + (arr - blur) * 2.6), 0, 255)
g = Image.fromarray(arr2.astype("uint8"))
g = ImageOps.autocontrast(g, cutoff=0.5)
# extra punch on feature edges, applied before downsizing
edges = g.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(1))
e = np.array(edges).astype(float) / 255
G0 = np.array(g).astype(float) / 255
G0 = np.clip(G0 - 0.9 * e, 0, 1)
g = Image.fromarray((G0 * 255).astype("uint8")).filter(ImageFilter.UnsharpMask(2, 200, 2))
rows = int(COLS * g.height / g.width * 0.5)
g = g.resize((COLS, rows), Image.LANCZOS)
al = Image.fromarray((a * 255).astype("uint8")).resize((COLS, rows), Image.LANCZOS)
G = np.array(g) / 255.0
A = np.array(al) / 255.0
G = np.clip((G - 0.08) / 0.84, 0, 1) ** 1.15
ramp = " .`',:;-~+=!/(|ilI1tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
out = ["".join(
    " " if A[y, x] < 0.4 else ramp[int(G[y, x] * (len(ramp) - 1))]
    for x in range(COLS)).rstrip() for y in range(rows)]
with open("ascii.txt", "w") as f:
    f.write("\n".join(out) + "\n")
# light theme: original tones, gamma-brightened skin, dark = dense
from PIL import ImageOps as _IO
gl = _IO.autocontrast(_IO.grayscale(im.convert("RGB")), cutoff=0.5)
lut = [min(255, int(255 * (i / 255) ** 0.35)) for i in range(256)]
gl = gl.point(lut).filter(ImageFilter.UnsharpMask(2, 150, 2)).resize((COLS, rows), Image.LANCZOS)
GL = np.array(gl) / 255.0
out_light = ["".join(
    " " if A[y, x] < 0.4 else ramp[min(40, int((1 - GL[y, x]) * (len(ramp) - 1)))]
    for x in range(COLS)).rstrip() for y in range(rows)]
with open("ascii-light.txt", "w") as f:
    f.write("\n".join(out_light) + "\n")
print(f"ascii.txt + ascii-light.txt: {COLS} cols x {rows} rows")
