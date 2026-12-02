"""2.16 check runs: measure the visible polish items (note outline, lyric colours, phrase marker, meter box, score /
streak digits, now-line glow, lines) on one frame; 2.15a's run 053641 for reference.

usage: python tools/checks/measure_run_216.py [run dir] [frame name]   (default: band-20261202-110407 3g1v_t048.png)
"""
import inspect
import os
import sys

import numpy as np
from PIL import Image

REPO = r'E:\Dev\ghwt\ghwt-wor-hud'
sys.path.insert(0, os.path.join(REPO, 'tools'))
import note_outline_216 as N  # noqa: E402

RUN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, 'tests', 'results', 'band-20261202-110407')
FRAME = sys.argv[2] if len(sys.argv) > 2 else '3g1v_t048.png'
OLD = os.path.join(REPO, 'tests', 'results', 'band-20261202-053641')
K = 1.5


def px(x):
    return x * K + 320


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(float)


a = load(os.path.join(RUN, FRAME))

# ---- 4.8 note outline (N.measure with a lower count floor: one frame)
src = inspect.getsource(N.measure).replace('n < 500', 'n < 40')
ns = dict(vars(N))
exec(src, ns)
g, meas, n = ns['measure'](RUN)
d = np.load(N.OUT)
sig, s, tex = float(d['sigma']), float(d['scale']), d['texels']
import wor_vocals as V  # noqa: E402
qh = V.NOTE_H_CANVAS * 32 / 17 * V.NOTE_QK
ys = (np.arange(32) + 0.5 - 16) * qh / 32
fine = np.arange(-16, 16, 0.02)
k = np.exp(-0.5 * (np.arange(-300, 301) * 0.02 / sig) ** 2)
pred = np.convolve(np.interp(fine, ys * s, tex, left=0, right=0), k / k.sum(), 'same')
i = np.argmax(np.where(fine > 0.5, pred, -1))
off = fine[i] - fine
o = np.argsort(off)
# background under the strip between notes (rows of the note band, columns with no note)
bgr = a[int(150 * K):int(160 * K), int(px(1150)):int(px(1180))].max(2)
print(f'4.8 outline: {n} wall cross-sections (one frame); strip background lum (max ch) median {np.median(bgr):.0f}')
print('   off(u, + inward)  2.16 drawn   predicted (over black)   WoR (4.8)')
wor = {-5: 14, -4: 56, -3: 99, 1: 249, 2: 135}
for x in [-6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4]:
    print(f'   {x:+3d}            {np.interp(x, g, meas):6.1f}     {np.interp(x, off[o], pred[o]):6.1f}'
          f'                 {wor.get(x, "")}')
hold = g[(meas >= 250)]
print(f'   >= 250 over {np.ptp(hold) if len(hold) else 0:.2f} u (predicted 2.50, WoR ~2.5)')

# outline colour: core pixels of upcoming notes
r = a[int(70 * K):int(160 * K), int(px(420)):int(px(1150))]
core = (r.max(2) > 240) & (r[..., 2] < 140)
print(f'   outline core colour (median of {core.sum()} px): '
      f'{np.median(r[core], 0).round().astype(int).tolist() if core.any() else "no upcoming note in this frame"} '
      f'(target 255,248,50)')

# ---- 4.12 / 4.13 lyric colours: row band of the lyrics, bright core pixels
ly0, ly1 = 258, 300


def word_rgb(x0, x1, blue):
    w = a[ly0:ly1, x0:x1]
    if blue:
        m = (w[..., 2] > 150) & (w[..., 2] - w[..., 0] > 60)
        sel = w[m]
        sel = sel[sel[:, 2] >= np.percentile(sel[:, 2], 70)]
    else:
        lum = w.mean(2)
        m = lum > 150
        sel = w[m]
        sel = sel[sel.mean(1) >= np.percentile(sel.mean(1), 70)]
    return np.median(sel, 0).round().astype(int).tolist(), len(sel)


def ends(mask_1d, base=0):
    """first and last index where mask_1d is set (+ base), or None when the element isn't in this frame"""
    nz = np.nonzero(mask_1d)[0]
    return [int(nz[0]) + base, int(nz[-1]) + base] if len(nz) else None


def guarded(label, fn):
    """one measurement: a frame without the element prints a line instead of stopping the script"""
    try:
        fn()
    except (IndexError, ValueError) as e:
        print(f'{label}: not measurable in this frame ({type(e).__name__})')


# upcoming words right of the now line, sung words left of it (px 330..920; 2.16a measured (95,81,220) in run 115533)
guarded('4.12', lambda: print('4.12 upcoming words (x 1180..2120):', word_rgb(1180, 2120, False), ' target (243,239,224)'))
guarded('4.13', lambda: print('4.13 sung words (x 330..920, bright blue core):', word_rgb(330, 920, True),
                              ' target (95,81,220); 2.15 blue (118,110,240)'))

# ---- 4.14 lyric band: column profile where no text (x 1400..1460 between "I" and "love"), vs above it
col = a[240:315, 1395:1465].mean(1).mean(1)
print('4.14 lyric band rows 240..314 (mean grey, x 1395..1465):', np.round(col).astype(int).tolist())

# ---- 4.6 phrase marker near x px 630: its columns and rows
def phrase_marker():
    seg = a[90:260, 600:660].mean(2)
    cx = 600 + int(np.argmax(seg[60:120].mean(0)))
    colv = a[90:260, cx]
    bgc = a[90:260, cx + 12]
    rows = ends((colv.mean(1) - bgc.mean(1)) > 10, 90)
    if rows is None or rows[1] - rows[0] < 20:                  # a marker spans ~138 px rows; 1-2 rows is noise
        print(f'4.6 phrase marker: none near px {cx} in this frame (its x is from run 110407 t048)')
        return
    print(f'4.6 phrase marker column px {cx}: rows with marker - bg > 10: {rows} (canvas {[y / K for y in rows]})')
    al = 160 / 255
    eff = (colv[50:130] - bgc[50:130] * (1 - al)).mean(0)
    print(f'   marker light (bar - bg x (1 - a)) per channel: {eff.round(1).tolist()} (target grey 57 = 91 x a)')


guarded('4.6', phrase_marker)

# ---- 4.15 meter box left rim (canvas x), row through the box middle
row = a[int(46 * K):int(54 * K), 500:560].mean(0).mean(1)
print('4.15 meter box: cols 500..559 grey:', np.round(row).astype(int).tolist())

# ---- 4.17 / 4.18 score / streak digits
sb = a[370:410, 1820:1985]
m = sb.min(2) > 150
guarded('4.17', lambda: print(f'4.17 score digits: rows {ends(m.any(1), 370)}, cols {ends(m.any(0), 1820)},'
                              f' grey p95 {np.percentile(sb.max(2)[m], 95):.0f} (target 240)'))
st = a[435:468, 1880:1965]
mo = (st[..., 0] > 120) & (st[..., 0] - st[..., 2] > 80)
guarded('4.18', lambda: print(
    f'4.18 streak digits: rows {ends(mo.any(1), 435)}, cols {ends(mo.any(0), 1880)}, colour (top 30%) '
    f'{np.median(st[mo][st[mo][:, 0] >= np.percentile(st[mo][:, 0], 70)], 0).round().astype(int).tolist()}'
    f' (target 211,99,38)'))
for f in sorted(os.listdir(OLD)):
    if f.endswith('.png'):
        b = load(os.path.join(OLD, f))
        sb2 = b[370:410, 1820:1985]
        m2 = sb2.min(2) > 150
        st2 = b[435:470, 1880:1965]
        mo2 = (st2[..., 0] > 120) & (st2[..., 0] - st2[..., 2] > 80)
        if m2.sum() > 50 and mo2.sum() > 30:
            print(f'   2.15a {f}: score rows {np.nonzero(m2.any(1))[0][[0, -1]] + 370}, streak rows '
                  f'{np.nonzero(mo2.any(1))[0][[0, -1]] + 435}, streak cols {np.nonzero(mo2.any(0))[0][[0, -1]] + 1880}')
            break

# ---- 4.3 now-line glow: green, 10th percentile over canvas rows 85..125, by signed distance
gr = a[int(85 * K):int(125 * K), :, 1]
p10 = np.percentile(gr, 10, axis=0)
nx = px(405.8)
bg = np.median(p10[int(px(440)):int(px(470))])
prof = {dd: p10[int(round(nx + dd * K))] - bg for dd in (-12, -9, -6, -4, 0, 2, 3, 4)}
print(f'4.3 now-line glow (green p10 - bg {bg:.0f}):', {k_: round(float(v), 1) for k_, v in prof.items()},
      ' WoR: core 91; trailing -4/-6/-9/-12: 66/52/35/23; leading 2/3/4: 59/36/25')

# ---- 4.5 lines: peak grey of the top / bottom line rows at a note-free column span
for nm, (y0, y1) in {'top': (90, 112), 'bottom': (240, 262)}.items():
    c = a[y0:y1, 1000:1150].mean(1).mean(1)
    print(f'4.5 {nm} line rows {y0}..{y1 - 1}:', np.round(c).astype(int).tolist())
