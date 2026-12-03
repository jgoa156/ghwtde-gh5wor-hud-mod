"""Mock v2 of the vocal notes (user 2026-11-10 after run band-20261110-204937: "you did not fix the size of the vocal
notes"). Measured in canvas units (ours 1.5 px a unit, WoR's 720p video 1 px a unit; both highways ~102 units tall):

                         WoR (wor_mic)      2.04        2.05 (now)
  wall centre spacing    9-10               14.0        11.3
  inside / wall peak     0.00-0.07          0.26        0.37   (2.05's glow fills the inside: a grey bar)
  outer height (yellow)  12-14              19-20       15-16
  back-to-back gap       8-13 (few 3-4)     2.7-3.3     2.7-3.3

The mock re-draws the run's unsung notes (right of the now line) with the note texture itself (wor_vocals._note's
drawing, stretched over each note's sprite the way the game does), first with the 2.05 constants (calibration: it
must match the frame), then with the proposed ones, and measures both the same way as the WoR frames.

usage: python tools/mock_notes_v2.py <run folder> <folder with wor_mic/m*.png>
"""
import glob
import os
import sys
from collections import Counter

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import wor_vocals as wv  # noqa: E402

RUN, WOR_DIR = sys.argv[1], sys.argv[2]
OUT = os.path.join(_TOOLS, '..', 'docs', 'mocks', 'mock_notes_v2.png')
U = 1.5                                   # px per canvas unit in our frames
HW = (960, 100, 2550, 248)                # our highway right of the now line (x0, y0, x1, y1)
QUAD_H = wv.NOTE_H_CANVAS * 32 / 17 * U   # the note sprite's height on screen, px
FRAMES = ['t098', 't108', 't162', 't174', 't190']

NOW = dict(h_k=0.8, edge_y=2.6, edge_x=1.8, inset=1.5, glow_blur=2.0, wall_blur=0.16, glow_grow=(2.0, 1.0), glow_gain=1.35)
NEW = dict(h_k=0.76, edge_y=2.4, edge_x=1.5, inset=5.0, glow_blur=1.2, wall_blur=0.3, glow_grow=(1.0, 0.6), glow_gain=1.0)
if len(sys.argv) > 3:                     # tuning: a dict literal of overrides
    NEW.update(eval(sys.argv[3]))


def note_tex(i, p):
    """wor_vocals._note's drawing with the given constants (same steps, same 4x supersampling)."""
    W, H, S = wv.NOTE_W, 32, wv.NOTE_S
    kx, ky = wv._note_k(i)
    ex, ey = max(1, round(p['edge_x'] * kx)), max(1, round(p['edge_y'] * ky))
    inset = round(min(p['inset'], 0.15 * wv.NOTE_BANDS[i] * 2 ** 0.25) * kx)   # short notes keep a body
    cy, half = (7 + 24) * S / 2, (24 - 7) * S / 2 * p['h_k']
    box = (ex // 2 + inset, round(cy - half), W * S - 1 - ex // 2 - inset, round(cy + half))
    big = (W * S, H * S)

    def outline(gx, gy):
        m = Image.new('L', big, 0)
        d = ImageDraw.Draw(m)
        x0, y0, x1, y1 = box
        d.rectangle((x0, y0, x1, y0 + gy), fill=255)
        d.rectangle((x0, y1 - gy, x1, y1), fill=255)
        d.rectangle((x0, y0, x0 + gx, y1), fill=255)
        d.rectangle((x1 - gx, y0, x1, y1), fill=255)
        return m

    def blur(m, s):
        return m.filter(ImageFilter.GaussianBlur((s * kx, s * ky)))

    def layer(rgb, m):
        return Image.merge('RGBA', [Image.new('L', big, c) for c in rgb] + [m])
    g = blur(outline(round(ex + p['glow_grow'][0] * kx), round(ey + p['glow_grow'][1] * ky)), p['glow_blur'])
    out = layer(wv.NOTE_GLOW, g.point(lambda v: min(255, int(v * p['glow_gain']))))
    out.alpha_composite(layer(wv.NOTE_RGB, blur(outline(ex, ey), p['wall_blur'])))
    core = blur(outline(max(1, round(max(0.3, p['edge_x'] / 3) * kx)), max(1, round(max(0.3, p['edge_y'] / 3) * ky))), 0.15)
    out.alpha_composite(layer(wv.NOTE_CORE, core.point(lambda v: v // 2)))
    return np.asarray(out.resize((W, H), Image.LANCZOS)).astype(float) / 255


def band(w_units):
    b = 0
    while b + 1 < len(wv.NOTE_BANDS) and w_units >= wv.NOTE_BANDS[b + 1]:
        b += 1
    return b


def yellow(a):
    return (a[..., 0] > 110) & (a[..., 1] > 110) & (a[..., 2] < a[..., 0] * 0.6)


def notes(a, box):
    x0, y0, x1, y1 = box
    lab, _ = ndimage.label(yellow(a[y0:y1, x0:x1]))
    out = []
    for s in ndimage.find_objects(lab):
        if s[0].stop - s[0].start > 8 and s[1].stop - s[1].start > 8:
            out.append((s[1].start + x0, s[1].stop + x0, s[0].start + y0, s[0].stop + y0))
    return sorted(out)


def visible_span(i, p):
    """The texture's columns that read as yellow over black (fractions of the width), as the frame's mask sees them."""
    t = note_tex(i, p)
    rgb = t[..., :3] * t[..., 3:] * 255
    m = yellow(rgb).any(0)
    xs = np.where(m)[0]
    return xs[0] / t.shape[1], (xs[-1] + 1) / t.shape[1]


def sprites(a):
    """Each unsung note's sprite (x0, x1, cy) on screen, from its yellow extent and the 2.05 texture's visible span."""
    out = []
    for x0, x1, y0, y1 in notes(a, HW):
        inside = a[y0 + 4:y1 - 4, x0 + 6:x1 - 6].mean() if x1 - x0 > 14 else 0
        if inside > 150:                  # a sung (filled) note: left as it is
            continue
        w = (x1 - x0)
        for _ in range(3):
            i = band(w / U)
            f0, f1 = visible_span(i, NOW)
            w = (x1 - x0) / (f1 - f0)
        sx0 = x0 - f0 * w
        out.append((sx0, sx0 + w, (y0 + y1) / 2, (x0, x1, y0, y1)))
    return out


def erase(a, boxes, pad=10):
    a = a.copy()
    for x0, x1, y0, y1 in boxes:
        ya, yb = max(HW[1], y0 - pad), min(HW[3] - 1, y1 + pad)
        xa, xb = max(0, x0 - pad), min(a.shape[1], x1 + pad)
        top, bot = a[ya, xa:xb].copy(), a[yb, xa:xb].copy()
        for y in range(ya, yb + 1):
            t = (y - ya) / max(1, yb - ya)
            a[y, xa:xb] = top * (1 - t) + bot * t
    return a


def draw(a, sp, p):
    a = a.copy()
    for sx0, sx1, cy, _ in sp:
        w = sx1 - sx0
        t = note_tex(band(w / U), p)
        # the sprite on screen, supersampled in x by bilinear resize of the texture to its screen size
        xa, ya = int(np.floor(sx0)), int(round(cy - QUAD_H * 16 / 32))
        tw, th = int(round(w + (sx0 - xa))), int(round(QUAD_H))
        im = Image.fromarray((t * 255).astype(np.uint8), 'RGBA').resize((max(2, tw), th), Image.BILINEAR)
        s = np.asarray(im).astype(float) / 255
        y0, y1 = max(0, ya), min(a.shape[0], ya + th)
        x0, x1 = max(0, xa), min(a.shape[1], xa + tw)
        s = s[y0 - ya:y1 - ya, x0 - xa:x1 - xa]
        al = s[..., 3:]
        a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - al) + s[..., :3] * 255 * al
    return a


def measure(frames, box, u):
    """(wall spacing, inside/peak, outer height, back-to-back gaps) in canvas units, as for the WoR frames."""
    S, I, H, G = [], [], [], []
    for a in frames:
        ns = notes(a.clip(0, 255).astype(int), box)
        for p, q in zip(ns, ns[1:]):
            d = q[0] - p[1]
            if 0 < d < 25 / u and abs((p[2] + p[3]) - (q[2] + q[3])) < 40:
                G.append(round(d * u))
        L = a.mean(2)
        for x0, x1, y0, y1 in ns:
            if x1 - x0 < 40 * (u if u > 1 else 1 / u) ** 0 * 1.0:
                continue
            xm = (x0 + x1) // 2
            pr = L[max(0, y0 - 5):y1 + 5, xm - 5:xm + 6].mean(1)
            lm = [k for k in range(1, len(pr) - 1) if pr[k] >= pr[k - 1] and pr[k] >= pr[k + 1] and pr[k] > 0.6 * pr.max()]
            H.append(round((y1 - y0) * u))
            if len(lm) >= 2:
                S.append(round((lm[-1] - lm[0]) * u))
                I.append(round(pr[lm[0]:lm[-1] + 1].min() / pr.max(), 1))
    med = lambda v: float(np.median(v)) if v else float('nan')  # noqa: E731
    small = [g for g in G if g < 8]
    return dict(spacing=med(S), inside=med(I), height=med(H), gaps=sorted(Counter(G).items()), tight=med(small))


def font(n):
    for f in ('arialbd.ttf', 'arial.ttf'):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            pass
    return ImageFont.load_default()


def label(im, text):
    d = ImageDraw.Draw(im)
    f = font(18)
    d.rectangle((0, 0, d.textlength(text, font=f) + 10, 24), fill=(0, 0, 0))
    d.text((5, 2), text, fill=(255, 255, 0), font=f)
    return im


def main():
    rows, cal, mn, mp = [], [], [], []
    for t in FRAMES:
        a = np.asarray(Image.open(os.path.join(RUN, f'3g1v_{t}.png')).convert('RGB')).astype(float)
        sp = sprites(a)
        clean = erase(a, [s[3] for s in sp])
        now = draw(clean, sp, NOW)
        new = draw(clean, sp, NEW)
        box = [s[3] for s in sp]
        if box:
            xa, xb = min(b[0] for b in box) - 12, max(b[1] for b in box) + 12
            ya, yb = min(b[2] for b in box) - 12, max(b[3] for b in box) + 12
            cal.append(np.abs(now[ya:yb, xa:xb] - a[ya:yb, xa:xb]).mean())
        mn.append(now)
        mp.append(new)
        rows.append((t, a, now, new))
    m_run = measure([r[1] for r in rows], HW, 1 / U)
    dg = []                                   # back-to-back pairs: the gap's change, note by note
    for _, _, now, new in rows:
        a, b = notes(now.clip(0, 255).astype(int), HW), notes(new.clip(0, 255).astype(int), HW)
        if len(a) == len(b):
            for k in range(len(a) - 1):
                g0 = (a[k + 1][0] - a[k][1]) / U
                if 0 < g0 < 8 and abs(a[k][2] + a[k][3] - a[k + 1][2] - a[k + 1][3]) < 40:
                    dg.append((b[k + 1][0] - b[k][1]) / U - g0)
    shift = float(np.median(dg)) if dg else float('nan')
    print('back-to-back pairs:', len(dg), 'gap change', round(shift, 1), 'units')
    m_now = measure(mn, HW, 1 / U)
    m_new = measure(mp, HW, 1 / U)
    wor = [np.asarray(Image.open(f).convert('RGB')).astype(float) for f in sorted(glob.glob(os.path.join(WOR_DIR, 'wor_mic', 'm*.png')))]
    m_wor = measure(wor, (330, 500, 1280, 594), 1.0)
    for k, m in (('run 2.05', m_run), ('2.05 re-drawn', m_now), ('proposed', m_new), ('WoR', m_wor)):
        print(f'{k:14s} spacing {m["spacing"]:.1f}  inside {m["inside"]:.2f}  height {m["height"]:.1f}  tight gap {m["tight"]:.1f}  gaps {m["gaps"]}')
    print('calibration: mean |re-drawn 2.05 - frame| over the notes:', [round(c, 1) for c in cal])

    # sheet: per frame NOW (the run) | PROPOSED, 2x; then WoR at the same scale
    CROP = (930, 100, 1830, 250)
    k = 2
    tiles = []
    for t, a, now, new in rows[:4]:
        for img, name in ((a, f'NOW 2.05 {t} (run)'), (new, f'PROPOSED {t}')):
            im = Image.fromarray(img.clip(0, 255).astype(np.uint8)).crop(CROP)
            tiles.append(label(im.resize((im.width * k, im.height * k), Image.LANCZOS), name))
    wor_tiles = []
    for m in ('m024', 'm121'):
        w = Image.open(os.path.join(WOR_DIR, 'wor_mic', m + '.png')).convert('RGB')
        bx = (330, 493, 930, 593)        # 600 x 100 units = our 900 x 150 px
        wor_tiles.append(label(w.crop(bx).resize((900 * k, 150 * k), Image.LANCZOS), f'WoR {m} (same scale)'))
    tw, th = tiles[0].size
    head = 150
    sheet = Image.new('RGB', (2 * tw + 24, head + (len(tiles) // 2 + 1) * (th + 8) + 8), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), 'mock_notes_v2: vocal notes as WoR (left: the 2.05 run, right: proposed; bottom: WoR at the same scale)',
           fill=(255, 255, 255), font=font(26))
    lines = [f'{n}: wall spacing {m["spacing"]:.1f} u, inside {m["inside"]:.2f} of the wall, height {m["height"]:.1f} u, '
             f'back-to-back gap {m["tight"] + (shift if n == "proposed" else 0):.1f} u'
             for n, m in (('WoR', m_wor), ('2.05 now', m_run), ('proposed', m_run | {k: m_new[k] for k in ('spacing', 'inside')} | {'height': m_run['height'] + m_new['height'] - m_now['height']}))]
    for j, s in enumerate(lines):
        d.text((10, 48 + j * 28), s, fill=(255, 255, 0) if j == 2 else (210, 210, 210), font=font(20))
    for j, im in enumerate(tiles):
        sheet.paste(im, (8 + (j % 2) * (tw + 8), head + (j // 2) * (th + 8)))
    for j, im in enumerate(wor_tiles):
        sheet.paste(im, (8 + j * (tw + 8), head + (len(tiles) // 2) * (th + 8)))
    sheet.save(OUT)
    print(os.path.abspath(OUT), sheet.size)


if __name__ == '__main__':
    main()
