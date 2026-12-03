"""The now line's core colour, measured cleanly (mock_line_cal_v1): at 1 px a canvas unit, in each frame the rows where
nothing else crosses near the line (no note, fill or trail within SIDE units each side: their pixels there are brighter
than the line's own halo), the brightest column over those rows, its mean; median over the frames, split green / SP by
hue. Same measure for our runs (2560x1080, 1.5 px a unit, downscaled) and WoR's 720p video frames (1 px a unit)."""
import glob
import os

import numpy as np
from PIL import Image

SIDE = (6, 14)          # units each side of the line checked for crossings (beyond the line's own core)
CROSS_SUM = 300         # an r+g+b above this there = something crosses that row


def frame_line(a, k_hint=None):
    """a: rows x cols x 3 at 1 px a unit around the line (line near the middle). -> (core rgb, n clean rows) or None"""
    lum = a.sum(2)
    k = int(np.median(lum, 0).argmax()) if k_hint is None else k_hint
    side = np.concatenate([a[:, max(0, k - SIDE[1]):max(0, k - SIDE[0])], a[:, k + SIDE[0]:k + SIDE[1]]], 1)
    clean = side.sum(2).max(1) < CROSS_SUM
    if clean.sum() < 15:
        return None
    b = a[clean]
    kk = int(b.sum(2).mean(0)[max(0, k - 2):k + 3].argmax()) + max(0, k - 2)
    return b[:, kk].mean(0), int(clean.sum())


def classify(c):
    return 'sp' if c[2] > c[0] + 60 and c[2] > 120 else 'g'


def run(folder):
    out = {'g': [], 'sp': []}
    for f in sorted(glob.glob(os.path.join(folder, '3g1v_t*.png'))):
        im = Image.open(f).convert('RGB')
        if np.asarray(im).mean() < 5:
            continue
        a = np.asarray(im.crop((869, 120, 989, 225)).resize((80, 70), Image.LANCZOS)).astype(float)
        r = frame_line(a)
        if r:
            out[classify(r[0])].append(r[0])
    return {k: (np.median(v, 0).astype(int), len(v)) for k, v in out.items() if v}


def wor(folder):
    out = {'g': [], 'sp': []}
    for f in sorted(glob.glob(os.path.join(folder, 'm*.png'))):
        a = np.asarray(Image.open(f).convert('RGB')).astype(float)[512:582, 299:499]
        r = frame_line(a)
        if r and r[0].sum() > 150:
            out[classify(r[0])].append(r[0])
    return {k: (np.median(v, 0).astype(int), len(v)) for k, v in out.items() if v}


if __name__ == '__main__':
    import sys
    for p in sys.argv[1:]:
        print(p, wor(p) if os.path.isdir(os.path.join(p)) and glob.glob(os.path.join(p, 'm*.png')) else run(p))
