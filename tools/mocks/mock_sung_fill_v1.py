"""Mock (user 2026-12-02 on run 001532: "when the note is filled it needs to be seamless ... it looks like a glowing border
with a yellow slightly different where it should be the same, also it should have no glow on the sides, only on top and
bottom"): our sung notes repainted as one solid bar the size of the note's outer box (outline included) in one yellow,
with the glow above and below only and crisp ends, next to WoR's (WOR Full Band.mp4 75 s) and ours.

usage: python tools/mock_sung_fill_v1.py <our frame png> <WoR frame png (720p)> <out png>
"""
import sys
import numpy as np
from PIL import Image, ImageDraw

SUNG = (252, 233, 17)          # WoR's sung bar (75 s, rows 104..113 at 720p); ours today (253, 231, 9) inside a dimmer ring
GLOW_PX = 4.5                  # soft top / bottom edge (px at 1080; WoR ~2-3 px at 720p)
NOW_X = 925                    # our now line (px): the sung notes are left of it


def segments(a, y0, y1, x1):
    reg = a[y0:y1, :x1]
    yl = (reg[..., 0] > 150) & (reg[..., 1] > 130) & (reg[..., 2] < 120)
    cols = yl.sum(0)
    out, start = [], None
    for x in range(len(cols)):
        if cols[x] > 0 and start is None:
            start = x
        if cols[x] == 0 and start is not None:
            out.append((start, x - 1))
            start = None
    if start is not None:
        out.append((start, len(cols) - 1))
    return out


def repaint(a, y0, y1, x1):
    """each sung note's own shape filled solid in one yellow, per column top..bottom; the glow is that shape blurred up
    and down only; the columns keep the edge fade (the original's brightness at the left clip)"""
    from scipy import ndimage
    b = a.copy().astype(float)
    reg = a[y0:y1, :x1].astype(float)
    R, G, B = reg[..., 0], reg[..., 1], reg[..., 2]
    yel = (R > 45) & (G > 0.72 * R) & (B < 0.5 * R)              # yellow at any brightness (the left fade included)
    ry = np.where(yel, R, 0)
    lmax = ndimage.maximum_filter(ry, size=(25, 25))
    core = yel & (ry >= 0.6 * lmax) & (lmax > 45)                 # the note box itself, not the glow joining neighbours
    lab, n = ndimage.label(core)
    mask = np.zeros(yel.shape, float)
    fade = np.zeros(yel.shape[1])
    bg = np.median(reg[~ndimage.binary_dilation(yel, iterations=14)].reshape(-1, 3), axis=0)
    for i in range(1, n + 1):
        comp = lab == i
        ys_all, xs_all = np.nonzero(comp)
        if len(xs_all) < 20:
            continue
        a0, a1 = xs_all.min(), xs_all.max()
        tops, bots, peak = {}, {}, {}
        for x in range(a0, a1 + 1):
            ys = np.nonzero(comp[:, x])[0]
            if not len(ys):
                continue
            m = R[ys, x].max()
            tops[x], bots[x], peak[x] = ys.min(), ys.max(), m
        if not tops:
            continue
        xs = sorted(tops)
        a0, a1 = xs[0], xs[-1]
        # the box's own extent: columns whose peak is at least half the note's (drops the glow past the ends)
        pk = max(peak.values())
        xs = [x for x in xs if peak[x] >= 0.5 * pk]
        a0, a1 = xs[0], xs[-1]
        t = ndimage.median_filter(np.array([tops.get(x, tops[a0]) for x in range(a0, a1 + 1)], float), 5)
        bt = ndimage.median_filter(np.array([bots.get(x, bots[a0]) for x in range(a0, a1 + 1)], float), 5)
        k = 0 if a1 - a0 < 14 else 3                               # square ends (the small diamond keeps its shape)
        for j, x in enumerate(range(a0, a1 + 1)):
            r = min(max(j, k), a1 - a0 - k)
            mask[int(t[r]):int(bt[r]) + 1, x] = 1.0
            fade[x] = min(1.0, pk / 250.0)
    soft = ndimage.gaussian_filter1d(mask, 0.6, axis=0)
    glow = ndimage.gaussian_filter1d(mask, GLOW_PX, axis=0) * 0.55
    alpha = np.clip(np.maximum(soft, glow), 0, 1) * fade[None, :]
    alpha[:, fade == 0] = 0
    out = reg.copy()
    # the old glow and rings: every yellow pixel of a repainted note's neighbourhood goes back to the strip's background
    near = ndimage.binary_dilation(mask > 0, iterations=12) & (fade[None, :] > 0)
    clear = near & ndimage.binary_dilation(yel, iterations=3)
    out[clear] = bg
    out = out * (1 - alpha[..., None]) + np.array(SUNG)[None, None, :] * alpha[..., None]
    b[y0:y1, :x1] = out
    return np.clip(b, 0, 255).astype(np.uint8)


def main(ours, wor, out):
    a = np.asarray(Image.open(ours).convert('RGB'))
    crop = (180, 110, 960, 205)                                   # our strip around the sung notes (2560x1080 frame)
    now = a[crop[1]:crop[3], crop[0]:crop[2]]
    mock = repaint(a, 120, 195, NOW_X)[crop[1]:crop[3], crop[0]:crop[2]]
    w = Image.open(wor).convert('RGB').crop((0, 80, 520, 140))   # WoR's sung notes (720p)
    k = 2
    rows = [('WoR (WOR Full Band.mp4, 75 s): one solid yellow bar, glow only above and below, crisp ends',
             w.resize((w.width * k * 3 // 2, w.height * k * 3 // 2), Image.LANCZOS)),
            ('ours now (run 2026-12-02 000726 t150): a fill inside a dimmer outline ring, glow on every side',
             Image.fromarray(now).resize((now.shape[1] * k, now.shape[0] * k), Image.LANCZOS)),
            ('MOCK: the whole note box filled in one yellow (252,233,17), glow top and bottom only, no glow past the ends',
             Image.fromarray(mock).resize((mock.shape[1] * k, mock.shape[0] * k), Image.LANCZOS))]
    W = max(r[1].width for r in rows)
    H = sum(r[1].height + 28 for r in rows)
    sheet = Image.new('RGB', (W, H), (60, 0, 0))
    dr = ImageDraw.Draw(sheet)
    y = 0
    for label, im in rows:
        dr.text((6, y + 8), label, fill=(255, 255, 255))
        sheet.paste(im, (0, y + 28))
        y += im.height + 28
    sheet.save(out)
    print('wrote', out)


if __name__ == '__main__':
    main(*sys.argv[1:4])
