"""The star power star's spin from a run's video (capture_band --video, 30 fps, 2560x1080): the now line's box per frame,
the star's angle (mod 72 deg) from the 5-fold phase of a ring around its centre, its spin (deg/s) from frame to frame,
and whether a white-hot ball shows in its middle.

usage: python tools/star_spin.py <run folder with 3g1v.mkv> <from s> <to s> [out png]
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

BOX = (869, 120, 989, 225)          # the vocal now line's crop (x 929), as measure_209
FPS = 30


def frames(mkv, t0, t1):
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    cmd = ['ffmpeg', '-loglevel', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', mkv,
           '-vf', f'crop={w}:{h}:{BOX[0]}:{BOX[1]}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[:n * w * h * 3], np.uint8).reshape(n, h, w, 3).astype(float)


def star_angle(a):
    """-> (angle mod 72, 5-fold strength, centre, core) or None: the star's centre = the point (near the line) whose ring
    has the strongest 5-fold pattern"""
    lum = a.sum(2)
    h, w = lum.shape
    yy, xx = np.mgrid[:h, :w]
    best = None
    for cy in range(20, h - 20, 2):
        for cx in range(w // 2 - 8, w // 2 + 9, 2):
            d = np.hypot(yy - cy, xx - cx)
            m = (d > 9) & (d < 22)
            th = np.arctan2(yy[m] - cy, xx[m] - cx)
            v = lum[m] - lum[m].mean()
            z = (v * np.exp(-5j * th)).sum() / m.sum()
            if best is None or abs(z) > best[1]:
                best = (z, abs(z), (cy, cx))
    z, s, (cy, cx) = best
    core = float(lum[cy - 3:cy + 4, cx - 3:cx + 4].mean() / 3)
    return (np.degrees(np.angle(z)) / 5) % 72, s, (cy, cx), core


def main():
    run, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    fr = frames(os.path.join(run, '3g1v.mkv'), t0, t1)
    res = [star_angle(a) for a in fr]
    ang = np.array([r[0] for r in res])
    st = np.array([r[1] for r in res])
    core = np.array([r[3] for r in res])
    d = (np.diff(ang) + 36) % 72 - 36                         # the smallest step mod 72
    on = st[1:] > np.percentile(st, 30)
    print(f'{len(fr)} frames  5-fold strength median {np.median(st):.1f}  core lum median {np.median(core):.0f}')
    print('step deg/frame (median, star on):', round(float(np.median(d[on])), 2), '-> deg/s', round(float(np.median(d[on])) * FPS, 1))
    print('steps:', ' '.join(f'{v:+.0f}' for v in d[:60]))
    if len(sys.argv) > 4:
        k = min(len(fr), 30)
        sheet = Image.new('RGB', (fr.shape[2] * 10, fr.shape[1] * ((k + 9) // 10)))
        for i in range(k):
            sheet.paste(Image.fromarray(fr[i].astype(np.uint8)), ((i % 10) * fr.shape[2], (i // 10) * fr.shape[1]))
        sheet.save(sys.argv[4])
        print('wrote', sys.argv[4])


if __name__ == '__main__':
    main()
