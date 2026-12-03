"""2.18 (mock_note_height_v1 row A, user "Build A + B"): WoR's thinner note walls.

Per column, per wall (tools/mock_note_height_v1.py wall_stats): WoR (31 frames) outer 13.72, hole 5.80, walls 3.72 /
4.19; ours (2.16 texels, runs 200742 + 202444) 14.68 / 4.72 / 5.0, the wall centres in the same place (~4.85-4.89 from
the note's middle). The mock scaled each captured wall by 0.78 about its own centre.

Here: the 2.16 texels' drawing (tools/note_outline_216.py's fit: texels linearly interpolated at `scale` x their
spacing, a Gaussian of `sigma`) is thinned by K about each wall's centre (the midpoint of its outer half-max edge, above
the venue, and its inner one, above the hole's floor; the hole's floor fills what the wall gives up), and the 32 texels
(symmetric, 0..255) are re-solved by bounded least squares to draw that. K is solved so the drawn outer height falls by
the measured 14.64 -> 13.72 (the capture's own blur, CAPTURE_SIGMA, added for the comparison). The end walls' span
across the note (_note's ywin: full to END_Y - END_RAMP, gone at END_Y) is scaled about the wall's centre by the same K.
The end walls' profile along the note is 2.16's.

Writes tools/data/note_outline_218.npz (read by wor_vocals.note_outline_216 from 2.18 on).

usage: python tools/note_outline_218.py
"""
import os
import sys

import numpy as np
from scipy import optimize
from scipy.optimize import lsq_linear

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import wor_vocals as V  # noqa: E402

DATA = os.path.join(_TOOLS, 'data')
SRC = os.path.join(DATA, 'note_outline_216.npz')
OUT = os.path.join(DATA, 'note_outline_218.npz')
OUTER_NOW, OUTER_WOR = 14.64, 13.72          # measured (canvas units)
CAPTURE_SIGMA = 0.35                          # the 2560x1080 -> canvas downsample, for comparing with the measurements
END_Y_216, END_RAMP_216 = 4.66 + 0.9, 1.2    # 2.16 ywin: clip((END_Y - |y|) / END_RAMP): the fade outer end, its width

with np.load(SRC) as d:
    C = {k: d[k] for k in d.files}
SIG, S = float(C['sigma']), float(C['scale'])
QH = V.NOTE_H_CANVAS * 32 / 17 * V.NOTE_QK
YS = (np.arange(32) + 0.5 - 16) * QH / 32
FINE = np.arange(-16, 16, 0.02)


def kern(sig):
    k = np.exp(-0.5 * (np.arange(-300, 301) * 0.02 / max(sig, 1e-3)) ** 2)
    return k / k.sum()


def drawn(t, extra=0.0):
    return np.convolve(np.interp(FINE, YS * S, t, left=0, right=0), kern(np.hypot(SIG, extra)), 'same')


def wall(p):
    """the lower wall of a symmetric profile: (outer edge, peak, inner edge, floor), drawn units from the middle"""
    lw = FINE >= 0
    f, q = FINE[lw], p[lw]
    i = int(np.argmax(q))
    pk = q[i]
    floor = q[:i].min()
    j = i + int(np.argmax(q[i:] < pk / 2))
    oe = f[j - 1] + (pk / 2 - q[j - 1]) / (q[j] - q[j - 1]) * (f[j] - f[j - 1])
    hin = floor + (pk - floor) / 2
    k = i - int(np.argmax(q[:i + 1][::-1] < hin))
    ie = f[k] + (hin - q[k]) / (q[k + 1] - q[k]) * (f[k + 1] - f[k])
    return oe, f[i], ie, floor


def stats(p):
    oe, pkx, ie, _ = wall(p)
    return 2 * oe, 2 * ie, oe - ie, (oe + ie) / 2


def thin(p, k):
    """p's two walls scaled by k about their centres; the hole's floor fills in"""
    oe, _, ie, _ = wall(p)
    wc = (oe + ie) / 2
    src = np.sign(FINE) * np.maximum(wc + (np.abs(FINE) - wc) / k, 0.0)
    return np.interp(src, FINE, p)


def main():
    t216 = C['texels']
    d216 = drawn(t216)
    o0, h0, w0, c0 = stats(drawn(t216, CAPTURE_SIGMA))
    print(f'2.16 drawn (+ capture blur): outer {o0:.2f}, hole {h0:.2f}, wall {w0:.2f}, wall centre {c0:.2f} '
          f'(measured 14.64-14.68 / 4.72 / 5.0 / ~4.85)')
    A = np.stack([drawn(np.eye(32)[j]) for j in range(32)], 1)
    A = A[:, :16] + A[:, 16:][:, ::-1]
    sel = np.abs(FINE) < 12.0

    def solve(k):
        T = thin(d216, k)
        th = lsq_linear(A[sel], T[sel], bounds=(0, 255)).x
        return np.r_[th, th[::-1]], T

    def outer_of(k):
        t, _ = solve(k)
        return stats(drawn(t, CAPTURE_SIGMA))[0]

    goal = o0 - (OUTER_NOW - OUTER_WOR)
    K = optimize.brentq(lambda k: outer_of(k) - goal, 0.6, 1.0, xtol=1e-4)
    t218, T = solve(K)
    d218 = drawn(t218)
    o1, h1, w1, c1 = stats(drawn(t218, CAPTURE_SIGMA))
    print(f'K {K:.3f}: 2.18 drawn (+ capture): outer {o1:.2f} ({o1 - o0:+.2f}; goal {goal - o0:+.2f}), hole {h1:.2f} '
          f'({h1 - h0:+.2f}; WoR - ours +1.08), wall {w1:.2f} ({w1 - w0:+.2f}; WoR - ours ~-1.0), centre {c1:.2f}')
    print(f'rms vs the thinned target {np.sqrt(np.mean((d218 - T)[sel] ** 2)):.2f} (lum); peak 2.16 {d216.max():.0f}, '
          f'2.18 {d218.max():.0f}')
    print('texels 2.16 16..31:', np.round(t216[16:]).astype(int).tolist())
    print('texels 2.18 16..31:', np.round(t218[16:]).astype(int).tolist())
    for y in np.arange(0, 10.01, 0.5):
        print(f'  {y:4.1f}  2.16 {np.interp(y, FINE, d216):6.1f}  target {np.interp(y, FINE, T):6.1f}  2.18 '
              f'{np.interp(y, FINE, d218):6.1f}')
    # the end walls' span across the note, scaled about the wall centre (texture units = drawn / S)
    wc_tex = c0 / S
    end_y = wc_tex + (END_Y_216 - wc_tex) * K
    end_ramp = END_RAMP_216 * K
    print(f'end walls: fade outer end {END_Y_216:.2f} -> {end_y:.2f} texture units, width {END_RAMP_216:.2f} -> {end_ramp:.2f}')
    np.savez(OUT, texels=t218, end_d=C['end_d'], end_v=C['end_v'], sigma=SIG, scale=S, K=K, end_y=end_y,
             end_ramp=end_ramp, src=os.path.basename(SRC))
    print('wrote', OUT)


if __name__ == '__main__':
    main()
