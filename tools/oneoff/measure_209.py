"""2.09 in game against WoR and 2.08: the now line's core colour (line_measure's clean rows), the star power star's colour
(mock_star_v1's measure: brightest 10 % of the star's box, over the frames where the star is there), the star power
highway's background (rows far from the line, above the notes' lane), the green glow beside the green line.

usage: python tools/measure_209.py <2.09 run> <2.08 run> <scratchpad with wor_mic/>
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import line_measure as lm  # noqa: E402

CROP = (869, 120, 989, 225)          # 120 x 105 at 1.5 px a unit around the vocal line (x 929)


def frames(run):
    for f in sorted(glob.glob(os.path.join(run, '3g1v_t*.png'))):
        im = Image.open(f).convert('RGB')
        a = np.asarray(im).astype(float)
        if a.mean() < 5:
            continue
        yield os.path.basename(f), a


def star(a):
    """the star's box (mock_star_v1.measure) -> brightest-10 % median, or None when no star (no bright cyan there)"""
    c = a[CROP[1]:CROP[3], CROP[0]:CROP[2]][30:80, 33:88]
    lum = c.sum(2)
    top = c[lum >= np.percentile(lum, 90)]
    m = np.median(top, 0)
    return m if m[2] > m[0] + 80 and m[2] > 150 else None


def sp_bg(a):
    """the vocal highway's background left of the line, rows 40..60 of the crop's height band: its median"""
    c = a[CROP[1]:CROP[3], 400:820]
    return np.median(c.reshape(-1, 3), 0)


def summary(run):
    stars, bgs_sp, bgs_g, glow = [], [], [], []
    line = lm.run(run)
    for name, a in frames(run):
        c = a[CROP[1]:CROP[3], CROP[0]:CROP[2]]
        r = lm.frame_line(np.asarray(Image.fromarray(c.astype(np.uint8)).resize((80, 70), Image.LANCZOS)).astype(float))
        kind = lm.classify(r[0]) if r else None
        s = star(a)
        if kind == 'sp':
            bgs_sp.append(sp_bg(a))
            if s is not None:
                stars.append(s)
        elif kind == 'g':
            bgs_g.append(sp_bg(a))
            # the glow 3..9 px (2..6 units) right of the line's peak column, clean rows only
            g = c.sum(2).mean(0)
            k = int(g[50:70].argmax()) + 50
            glow.append(np.median(c[:, k + 3:k + 9].reshape(-1, 3), 0))
    med = lambda v: tuple(int(x) for x in np.median(v, 0)) if v else None  # noqa: E731
    return dict(line=line, star=(med(stars), len(stars)), bg_sp=(med(bgs_sp), len(bgs_sp)),
                bg_g=(med(bgs_g), len(bgs_g)), glow=(med(glow), len(glow)))


if __name__ == '__main__':
    run9, run8, ref = sys.argv[1:4]
    print('WoR line', lm.wor(os.path.join(ref, 'wor_mic')), ' WoR star (m073) 48,214,254')
    for tag, run in (('2.08', run8), ('2.09', run9)):
        s = summary(run)
        for k, v in s.items():
            print(tag, k, v)
