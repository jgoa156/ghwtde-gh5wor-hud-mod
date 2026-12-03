"""2.16 (polish 4.8, approved as mocked: mock_polish_v1.note_outline): the vocal notes' outline profiles, solved so the
game draws the mock's look.

The mock remaps our drawn outline's luminance by class (inside the rectangle, the core where lum > 150, outside) and
recolours it WoR's yellow. The note texture is 32 rows across a ~32.5-unit sprite (~1 texel a unit), so the game's
drawing softens it: remapping the texels themselves would not land on the mock. Instead:

1. measure our drawn top / bottom walls (unsung notes right of the now line, run band-20261202-034326: 2.15, whose note
   texture is 2.12's `_note_212`), aligned on each wall's peak, in units, + toward the note's middle;
2. fit the drawing: the texels linearly interpolated at `scale` x their nominal spacing, then a Gaussian of `sigma`
   units (pixel phase and the capture), so 2.12's texels give the measured profile;
3. target = the mock's remap of the measured profile; solve the 32 texels (symmetric, 0..255) by bounded least squares
   so the fitted drawing lands on it;
4. the end walls: 2.12's end-wall profile (fine along the note, so only `sigma` softens it) drawn, remapped the same way
   by side, and solved on a END_STEP grid.

Writes tools/data/note_outline_216.npz (read by wor_vocals.note_outline_216). Prints the drawn result next to the target
and WoR's numbers (HANDOFF 4.8).

usage: python tools/note_outline_216.py [run dir]
"""
import glob
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage, optimize
from scipy.optimize import lsq_linear

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import wor_vocals as V  # noqa: E402

RUN = os.path.join(_TOOLS, '..', 'tests', 'results', 'band-20261202-034326')
OUT = os.path.join(_TOOLS, 'data', 'note_outline_216.npz')
NOW_X, K = 405.8, 1.5                  # the 3g1v now line (canvas x); 2560x1080 px per canvas unit
END_STEP, END_SMOOTH = 0.1, 4.0


def remap(lum, side):
    """mock_polish_v1.note_outline's maps: side > 0 inside the rectangle, < 0 outside; the core where lum > 150"""
    out = np.where(side > 0, np.interp(lum, [0, 92, 193, 255], [0, 135, 249, 255]),
                   np.interp(lum, [0, 24, 66, 121, 255], [0, 14, 56, 99, 255]))
    return np.where(lum > 150, np.interp(lum, [150, 225, 255], [205, 255, 255]), out)


def measure(run):
    """our drawn wall (mean over columns): (offsets from the peak, units, + toward the middle; lum)"""
    grid = np.arange(-7, 7.01, 0.25)
    acc, n = np.zeros(len(grid)), 0
    for p in sorted(glob.glob(os.path.join(run, '3g1v_t*.png'))):
        a = np.asarray(Image.open(p).convert('RGB')).astype(float)
        r = a[int(70 * K):int(160 * K), int((NOW_X + 15) * K + 320):int(1150 * K + 320)]
        lum = r.max(2)
        core = (r[..., 0] > 120) & (r[..., 1] > 90) & (r[..., 0] - r[..., 2] > 80) & (lum > 180)
        for c in range(8, r.shape[1] - 8, 3):
            lab, k = ndimage.label(core[:, c])
            if k != 2 or any(ndimage.label(core[:, c + dc])[1] != 2 for dc in (-8, 8)):
                continue                                   # two walls, no end wall within 8 px
            sl = ndimage.find_objects(lab)
            if max(s[0].stop - s[0].start for s in sl) > 8:
                continue
            col = lum[:, c]
            for j, s in enumerate(sl):
                i = s[0].start + int(np.argmax(col[s[0]]))
                if not 1 <= i < len(col) - 1:
                    continue
                dd = col[i - 1] - 2 * col[i] + col[i + 1]
                off = 0.5 * (col[i - 1] - col[i + 1]) / dd if dd < 0 else 0.0
                ys = (np.arange(len(col)) - (i + off)) / K * (1 if j == 0 else -1)
                o = np.argsort(ys)
                acc += np.interp(grid, ys[o], col[o], left=np.nan, right=np.nan)
                n += 1
    if n < 500:
        raise SystemExit(f'only {n} wall cross-sections in {run}')
    return grid, acc / n, n


def main():
    run = sys.argv[1] if len(sys.argv) > 1 else RUN
    g, meas, n = measure(run)
    c = V.v3_cal()
    Q, Vv, Hn, DQ = c['Q'], c['V'], c['Hw'], c['DQN']
    qh = V.NOTE_H_CANVAS * 32 / 17 * V.NOTE_QK
    ys = (np.arange(32) + 0.5 - 16) * qh / 32
    t_old = np.interp(ys, Q, Vv.max(1), left=0, right=0)          # 2.12's texels (lum)
    fine = np.arange(-16, 16, 0.02)

    def kern(sig):
        k = np.exp(-0.5 * (np.arange(-300, 301) * 0.02 / max(sig, 1e-3)) ** 2)
        return k / k.sum()

    def drawn(t, sig, s):
        return np.convolve(np.interp(fine, ys * s, t, left=0, right=0), kern(sig), 'same')

    def lower_wall(d):
        i = np.argmax(np.where(fine > 0.5, d, -1))
        off = fine[i] - fine
        o = np.argsort(off)
        return fine[i], off[o], d[o]

    def err(p):
        _, off, dd = lower_wall(drawn(t_old, *p))
        w = np.abs(g) <= 5.0
        return np.sqrt(np.mean((np.interp(g, off, dd) - meas)[w] ** 2))

    best = min((err((a, b)), a, b) for a in np.arange(0.0, 1.21, 0.05) for b in np.arange(0.85, 1.21, 0.025))
    fit = optimize.minimize(err, best[1:], method='Nelder-Mead')
    sig, s = fit.x
    qp, _, _ = lower_wall(drawn(t_old, sig, s))
    print(f'{n} cross-sections; fit sigma {sig:.3f} u, scale {s:.4f}, rms {fit.fun:.2f}; drawn peak at q {qp:.2f}')

    # the top / bottom walls
    off = qp - np.abs(fine)                                          # + toward the middle
    T = remap(np.interp(off, g, meas, left=0, right=meas[-1]), np.sign(off + 1e-9))
    A = np.stack([drawn(np.eye(32)[k], sig, s) for k in range(32)], 1)
    A = A[:, :16] + A[:, 16:][:, ::-1]                                # symmetric: texel k = texel 31 - k
    sel = np.abs(fine) < 12.0
    th = lsq_linear(A[sel], T[sel], bounds=(0, 255)).x
    texels = np.r_[th, th[::-1]]
    d_new = drawn(texels, sig, s)
    d_old = drawn(t_old, sig, s)
    print(f'walls: rms vs target {np.sqrt(np.mean((d_new - T)[sel] ** 2)):.2f}')
    print('   off   ours  target   new    (WoR, HANDOFF 4.8: 255 over ~2.5 u; 1 / 2 u in 249 / 135; 3 / 4 / 5 out '
          '99 / 56 / 14)')
    for o in np.arange(-6, 4.01, 0.5):
        q = qp - o
        print(f'  {o:+5.1f} {np.interp(o, g, meas):6.1f} {np.interp(q, fine, T):6.1f} {np.interp(q, fine, d_new):6.1f}')
    lw = fine > 0.5
    print(f'  >= 250 over {np.ptp(fine[(d_new >= 250) & lw]):.2f} u (2.12: {np.ptp(fine[(d_old >= 225) & lw]):.2f} u '
          f'>= 225); texels 16..31: {np.round(texels[16:]).astype(int).tolist()}')

    # the end walls: 2.12's (Hn x NOTE_END_HPEAK x the walls' peak), + toward the middle
    dfine = np.arange(-10, 10, 0.02)
    pk = Vv[np.abs(Q) <= 6].max()
    e_old = np.interp(np.abs(dfine), DQ[DQ >= 0], Hn[len(DQ) // 2:], right=0) * V.NOTE_END_HPEAK * pk
    k0 = kern(sig)
    e_drawn = np.convolve(e_old, k0, 'same')
    e_T = remap(e_drawn, np.sign(dfine + 1e-9))
    end_d = np.arange(-8, 8 + 1e-9, END_STEP)
    B = np.stack([np.convolve(np.interp(dfine, end_d, np.eye(len(end_d))[j], left=0, right=0), k0, 'same')
                  for j in range(len(end_d))], 1)
    es = np.abs(dfine) < 9.0
    # smooth (second differences, END_SMOOTH): unregularised the fine grid rings (spikes in the tails that only the fitted
    # blur hides; one frame's drawing is sharper than the fit's mean over pixel phases)
    D2 = (np.eye(len(end_d), k=-1) - 2 * np.eye(len(end_d)) + np.eye(len(end_d), k=1))[1:-1] * END_SMOOTH
    end_v = lsq_linear(np.r_[B[es], D2], np.r_[e_T[es], np.zeros(len(D2))], bounds=(0, 255)).x
    e_new = B @ end_v
    print(f'end walls: rms vs target {np.sqrt(np.mean((e_new - e_T)[es] ** 2)):.2f}')
    for d in np.arange(-5, 4.01, 1.0):
        print(f'  {d:+5.1f} ours {np.interp(d, dfine, e_drawn):6.1f} target {np.interp(d, dfine, e_T):6.1f} '
              f'new {np.interp(d, dfine, e_new):6.1f}')
    np.savez(OUT, texels=texels, end_d=end_d, end_v=end_v, sigma=sig, scale=s, measured_off=g, measured=meas,
             columns=n, run=os.path.basename(os.path.normpath(run)))
    print('wrote', os.path.abspath(OUT))


if __name__ == '__main__':
    main()
