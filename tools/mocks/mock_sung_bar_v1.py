"""Mock (nothing built): the settled sung bar (the sung fill more than ~100 units behind the now line). Run 110407
(2.16) measured ours at FWHM 17.0 units (bar + glow), WoR's ~14; polish 4.9 (approved) only reshaped the swell within
~110 units of the now line. Mock: each settled column's vertical profile squeezed about the bar's centre by 14 / ours.

usage: python tools/mock_sung_bar_v1.py <our run dir> <t> <WoR 720p frame> <out png>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
from mock_polish_v1 import ours, wor, zoom, side, NOW_X, TOP_Y, BOT_Y  # noqa: E402
from mock_wor_check_v1 import label_rows  # noqa: E402

WOR_NOW_X = 404.9
TARGET = 14.0


def fwhm_cols(a, x0, x1):
    """median FWHM (units = canvas px) of the yellow sung bar over columns x0..x1 (green channel above the strip's
    dark background), and each column's (centre, fwhm)"""
    y0, y1 = TOP_Y + 4, BOT_Y - 3
    out = {}
    for x in range(int(x0), int(x1)):
        g = a[y0:y1, x, 1] - np.median(a[y0:y1, x, 1])
        r = a[y0:y1, x, 0]
        if g.max() < 120 or r[g.argmax()] < 150:          # a yellow bar (R and G high), not a cyan one
            continue
        half = g.max() / 2
        idx = np.nonzero(g >= half)[0]
        # the contiguous run round the peak
        p = g.argmax()
        lo = p
        while lo > 0 and g[lo - 1] >= half:
            lo -= 1
        hi = p
        while hi < len(g) - 1 and g[hi + 1] >= half:
            hi += 1
        # sub-pixel edges
        fl = lo - (g[lo] - half) / max(g[lo] - g[lo - 1], 1e-6) if lo > 0 else lo
        fh = hi + (g[hi] - half) / max(g[hi] - g[hi + 1], 1e-6) if hi < len(g) - 1 else hi
        out[x] = (y0 + (fl + fh) / 2, fh - fl)
    return out


def squeeze(a, cols, target, R=14.0):
    """the bar's own light (above a straight background line between c - R and c + R) squeezed about c"""
    out = a.copy()
    y0, y1 = TOP_Y + 4, BOT_Y - 3
    ys = np.arange(y0, y1, dtype=float)
    for x, (c, fw) in cols.items():
        k = fw / target                                # > 1: sample further out = narrower
        src = c + (ys - c) * k
        inside = np.abs(ys - c) <= R
        for ch in range(3):
            col = a[y0:y1, x, ch]
            lo, hi = np.interp(c - R, ys, col), np.interp(c + R, ys, col)
            bg = lo + (hi - lo) * np.clip((ys - (c - R)) / (2 * R), 0, 1)
            light = np.where(inside, np.clip(col - bg, 0, None), 0.0)
            moved = np.interp(src, ys, light, left=0.0, right=0.0)
            out[y0:y1, x, ch] = np.where(inside, bg + moved, col)
    return out


def main(run, t, wor_png, out_png):
    o = ours(run, int(t))
    w = np.asarray(Image.open(wor_png).convert('RGB')).astype(float)
    ox0, ox1 = NOW_X - 260, NOW_X - 100
    wx0, wx1 = WOR_NOW_X - 260, WOR_NOW_X - 100
    oc = fwhm_cols(o, ox0, ox1)
    wc = fwhm_cols(w, wx0, wx1)
    om = float(np.median([v[1] for v in oc.values()])) if oc else float('nan')
    wm = float(np.median([v[1] for v in wc.values()])) if wc else float('nan')
    near = dict(oc)                                   # the block ends (too dim for the test): their neighbour's profile
    for x in range(int(ox0) - 3, int(ox1) + 3):
        if x not in near:
            for dx in (1, -1, 2, -2, 3, -3):
                if x + dx in oc:
                    near[x] = oc[x + dx]
                    break
    m = squeeze(o, near, TARGET)
    mc = fwhm_cols(m, ox0, ox1)
    mm = float(np.median([v[1] for v in mc.values()])) if mc else float('nan')
    print(f'FWHM median: WoR {wm:.1f} ({len(wc)} cols) | ours {om:.1f} ({len(oc)} cols) | mock {mm:.1f}')
    z = lambda a, cx: zoom(a[TOP_Y + 10:BOT_Y - 5, int(cx) - 270:int(cx) - 90], 3)   # noqa: E731
    rows = [(f'settled sung bar 3x (100-270 units behind the now line): WoR band 74.9 s FWHM {wm:.1f} | ours {os.path.basename(run)[-6:]} '
             f't{int(t):03d} FWHM {om:.1f} | MOCK FWHM {mm:.1f} (each column squeezed about its centre)',
             side(z(w, WOR_NOW_X), z(o, NOW_X), z(m, NOW_X)))]
    label_rows(rows).save(out_png)
    print(out_png)


if __name__ == '__main__':
    main(*sys.argv[1:5])
