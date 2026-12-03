"""Mock v3 of the vocal notes (user 2026-11-10 on 2.06 in game: "LEFT AND RIGHT BORDERS OF THE VOCAL NOTES ARE STILL NOT
THINNER AND YOU MADE THE NOTE PRECISION HIT TUBE SMALLER, WHICH I DIDNT ... ASK FOR").

Why 2.06 missed:
  - the end walls: one 256-texel texture per length band is stretched along the note, so a long note has < 1 texel a
    unit (band 11: 0.4); a 1.5-unit wall can't be thinner than a texel there, and the glow reached 1.0 unit further out
    at the ends than at the top (0.6). Measured on the renders: top wall ~6 px, ends 4-6 px (about the same).
  - the hit fill: the plugin clamps the sung stretch to the outline's inside (kVNoteIn) + 0.75; 2.06's 5-unit end inset
    moved that inside 3.5 units in at each end (the fill ~7 units shorter), and kVFillOverlapY went 3.6 -> 3.4.
Proposed: textures 1024 texels long (4x: band 11 1.6 texels a unit), end walls 0.9 units with a soft x blur and no
extra glow at the ends; the hit fill's reach back to 2.05's exactly (kVFillIn = 2.05's inside, kVFillOverlapY 3.6),
the outline as 2.06 otherwise (spacing, dark inside, gaps).

Rows: real frame (run band-20261110-204937 t108, notes re-drawn), then a sung demo on the same highway scale (1.5 px a
unit): back-to-back notes of 12..300 units, the now line in the third note, sung notes filled the plugin's way.

usage: python tools/mock_notes_v3.py <run folder> <folder with wor_mic/m*.png>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import wor_vocals as wv  # noqa: E402
import mock_notes_v2 as m2  # noqa: E402  (argv: run folder, WoR folder)

OUT = os.path.join(_TOOLS, '..', 'docs', 'mocks', 'mock_notes_v3.png')
U = 1.5
QUAD_H = wv.NOTE_H_CANVAS * 32 / 17 * U

BASE = dict(note_w=256, h_k=0.8, edge_y=2.6, edge_x=1.8, inset=1.5, inset_max=1.0, glow_blur=(2.0, 2.0),
            wall_blur=(0.16, 0.16), glow_grow=(2.0, 1.0), glow_gain=1.35, fill_in=None, fill_ov_y=3.6)
V205 = dict(BASE)
V206 = dict(BASE, h_k=0.76, edge_y=2.4, edge_x=1.5, inset=5.0, inset_max=0.15, glow_blur=(1.2, 1.2),
            wall_blur=(0.3, 0.3), glow_grow=(1.0, 0.6), glow_gain=1.0, fill_ov_y=3.4)
PROP = dict(V206, note_w=1024, edge_x=0.9, wall_blur=(0.45, 0.3), glow_grow=(0.2, 0.6), glow_blur=(0.9, 1.2),
            fill_in='2.05', fill_ov_y=3.6)
VARIANTS = (('2.05', V205), ('2.06 (installed)', V206), ('PROPOSED', PROP))


def kxy(i, p):
    mid = wv.NOTE_BANDS[i] * 2 ** 0.25
    return p['note_w'] / mid * wv.NOTE_S, 32 / (wv.NOTE_H_CANVAS * 32 / 17) * wv.NOTE_S


def outline_geom(i, p):
    W, S = p['note_w'], wv.NOTE_S
    kx, ky = kxy(i, p)
    ex, ey = max(1, round(p['edge_x'] * kx)), max(1, round(p['edge_y'] * ky))
    inset = round(min(p['inset'], p['inset_max'] * wv.NOTE_BANDS[i] * 2 ** 0.25) * kx)
    cy, half = (7 + 24) * S / 2, (24 - 7) * S / 2 * p['h_k']
    return ex, ey, (ex // 2 + inset, round(cy - half), W * S - 1 - ex // 2 - inset, round(cy + half))


def interior(i, p):
    ex, ey, (x0, y0, x1, y1) = outline_geom(i, p)
    w, h = p['note_w'] * wv.NOTE_S, 32 * wv.NOTE_S
    return (x0 + ex + 1) / w, (x1 - ex) / w, (y0 + ey + 1) / h, (y1 - ey) / h


def fill_span(i, p):
    """the hit fill's clamp (fractions of the sprite): 2.05's inside when fill_in == '2.05', else the outline's"""
    fx0, fx1, _, _ = interior(i, V205 if p['fill_in'] == '2.05' else p)
    _, _, iy0, iy1 = interior(i, p)
    return fx0, fx1, iy0, iy1


_tex = {}


def note_tex(i, p):
    key = (i, tuple(sorted((k, str(v)) for k, v in p.items())))
    if key in _tex:
        return _tex[key]
    W, H, S = p['note_w'], 32, wv.NOTE_S
    kx, ky = kxy(i, p)
    ex, ey, box = outline_geom(i, p)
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
        return m.filter(ImageFilter.GaussianBlur((s[0] * kx, s[1] * ky)))

    def layer(rgb, m):
        return Image.merge('RGBA', [Image.new('L', big, c) for c in rgb] + [m])
    g = blur(outline(round(ex + p['glow_grow'][0] * kx), round(ey + p['glow_grow'][1] * ky)), p['glow_blur'])
    out = layer(wv.NOTE_GLOW, g.point(lambda v: min(255, int(v * p['glow_gain']))))
    out.alpha_composite(layer(wv.NOTE_RGB, blur(outline(ex, ey), p['wall_blur'])))
    core = blur(outline(max(1, round(max(0.3, p['edge_x'] / 3) * kx)), max(1, round(max(0.3, p['edge_y'] / 3) * ky))),
                (0.15, 0.15))
    out.alpha_composite(layer(wv.NOTE_CORE, core.point(lambda v: v // 2)))
    t = np.asarray(out.resize((W, H), Image.LANCZOS)).astype(float) / 255
    _tex[key] = t
    return t


def blit(a, t, sx0, w, cy, qh=QUAD_H):
    xa, ya = int(np.floor(sx0)), int(round(cy - qh / 2))
    tw, th = int(round(w + (sx0 - xa))), int(round(qh))
    s = np.asarray(Image.fromarray((t * 255).astype(np.uint8), 'RGBA').resize((max(2, tw), th), Image.BILINEAR))
    s = s.astype(float) / 255
    y0, y1, x0, x1 = max(0, ya), min(a.shape[0], ya + th), max(0, xa), min(a.shape[1], xa + tw)
    s = s[y0 - ya:y1 - ya, x0 - xa:x1 - xa]
    al = s[..., 3:]
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - al) + s[..., :3] * 255 * al


def fill(a, i, p, sx0, w, cy, upto):
    """the plugin's hit fill: the sung stretch (from the note's start to `upto`) clamped to fill_span +- 0.75 units,
    up and down the inside +- fill_ov_y units, its top and bottom FILL_SOFT units soft (_fill_tex); NOTE_RGB, opaque"""
    fx0, fx1, iy0, iy1 = fill_span(i, p)
    top = cy - QUAD_H / 2
    lo, hi = sx0 + fx0 * w - wv.FILL_OVERLAP * U, sx0 + fx1 * w + wv.FILL_OVERLAP * U
    x0, x1 = max(lo, sx0), min(hi, upto)
    if x1 <= x0:
        return
    y0, y1 = top + iy0 * QUAD_H - p['fill_ov_y'] * U, top + iy1 * QUAD_H + p['fill_ov_y'] * U
    ys = np.arange(int(y0) - 1, int(y1) + 2)
    yy = ys + 0.5
    hh = (y1 - y0) / 2
    t = np.clip((hh - np.abs(yy - (y0 + y1) / 2)) / (wv.FILL_SOFT * U), 0, 1)
    al = t * t * (3 - 2 * t)
    xs = np.arange(int(np.floor(x0)), int(np.ceil(x1)))
    cov = np.clip(np.minimum(xs + 1, x1) - np.maximum(xs, x0), 0, 1)
    A = al[:, None] * cov[None, :]
    sub = a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    sub[:] = sub * (1 - A[..., None]) + np.array(wv.NOTE_RGB, float) * A[..., None]


def band(w_units):
    return m2.band(w_units)


def fwhm(p):
    p = np.asarray(p, float)
    p = p - p.min()
    i = int(p.argmax())
    h = p[i] / 2
    l = r = i
    while l > 0 and p[l - 1] > h:
        l -= 1
    while r < len(p) - 1 and p[r + 1] > h:
        r += 1
    return r - l + 1


def walls(p, lengths):
    """(top wall FWHM, end wall FWHM) in units for single notes of the given lengths, drawn alone at 4x the screen
    resolution (6 px a unit) so the measure isn't limited by our pixels"""
    out = []
    k = 4
    for L in lengths:
        a = np.zeros((int(QUAD_H * k) + 40, int((L + 20) * U * k), 3))
        i = band(L)
        t = note_tex(i, p)
        blit(a, t, 10 * U * k, L * U * k, a.shape[0] / 2, QUAD_H * k)
        lum = a.mean(2)
        cy, xm = a.shape[0] // 2, a.shape[1] // 2
        top = fwhm(lum[:cy, xm]) / (U * k)
        end = fwhm(lum[cy, :int((10 + min(L / 2, 8)) * U * k)]) / (U * k)
        out.append((L, round(top, 1), round(end, 1)))
    return out


def demo(p, w_px=1500, h_px=150):
    """a sung demo: back-to-back notes (each sprite starts where the last ends), the now line at 60 % of the third"""
    a = np.zeros((h_px, w_px, 3))
    lens = [12, 18, 30, 45, 24, 70, 140, 300]
    x = 20.0
    cys = [60, 60, 75, 75, 60, 90, 75, 60]
    spr = []
    for L, cy in zip(lens, cys):
        spr.append((x, L * U, cy, band(L)))
        x += L * U
    now = spr[2][0] + 0.6 * spr[2][1]
    for sx0, w, cy, i in spr:
        blit(a, note_tex(i, p), sx0, w, cy)
    for sx0, w, cy, i in spr:
        if sx0 < now:
            fill(a, i, p, sx0, w, cy, now)
    a[10:h_px - 10, int(now) - 1:int(now) + 2] = (60, 200, 60)
    return a


def font(n):
    return m2.font(n)


def label(im, text):
    return m2.label(im, text)


def main():
    # 1. the real frame, its unsung notes re-drawn
    fr = np.asarray(Image.open(os.path.join(m2.RUN, '3g1v_t108.png')).convert('RGB')).astype(float)
    sp = m2.sprites(fr)
    clean = m2.erase(fr, [s[3] for s in sp])
    CROP = (930, 100, 1830, 250)
    tiles = []
    for name, p in VARIANTS[1:]:
        a = clean.copy()
        for sx0, sx1, cy, _ in sp:
            blit(a, note_tex(band((sx1 - sx0) / U), p), sx0, sx1 - sx0, cy)
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).crop(CROP)
        tiles.append(label(im.resize((im.width * 2, im.height * 2), Image.LANCZOS), f'{name}: run t108, notes re-drawn'))
    # 2. the sung demo per variant, and a 4x zoom of the joint between the 4th and 5th notes
    demos, zooms, zfill = [], [], []
    for name, p in VARIANTS:
        d = demo(p)
        im = Image.fromarray(d.clip(0, 255).astype(np.uint8))
        demos.append(label(im.resize((1800, 180), Image.LANCZOS), f'{name}: sung demo (now line green; left of it sung)'))
        x = 20 + (12 + 18 + 30 + 45) * U
        z = im.crop((int(x - 60), 30, int(x + 60), 110))
        zooms.append(label(z.resize((z.width * 5, z.height * 5), Image.LANCZOS), f'{name}: 5x, the end walls'))
        nx = 20 + (12 + 18 + 0.6 * 30) * U
        z = im.crop((int(nx - 75), 35, int(nx + 45), 115))
        zfill.append(label(z.resize((z.width * 5, z.height * 5), Image.LANCZOS), f'{name}: 5x, the hit fill at the now line'))
    meas = {name: walls(p, [12, 30, 70, 150, 300, 600]) for name, p in VARIANTS}
    for name, m in meas.items():
        print(name, '(length, top wall FWHM u, end wall FWHM u):', m)
    for name, p in VARIANTS:
        fx = [round((fill_span(i, p)[1] - fill_span(i, p)[0]) * wv.NOTE_BANDS[i] * 2 ** 0.25, 1) for i in (0, 3, 6, 9)]
        print(name, 'hit fill reach at band middles 0/3/6/9 (units, before the 0.75 overlap):', fx, 'up/down', p['fill_ov_y'])

    W = 1800
    head = 210
    rows = [tiles[0], tiles[1]] + demos
    zw = sum(z.width for z in zooms) + 16 * len(zooms)
    H = head + sum(r.height + 10 for r in rows) + 2 * (zooms[0].height + 16) + 10
    sheet = Image.new('RGB', (max(W, zw) + 16, H), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), 'mock_notes_v3: thinner end walls (all lengths), the hit fill back to 2.05\'s size',
           fill=(255, 255, 255), font=font(28))
    y = 50
    for name, m in meas.items():
        s = ', '.join(f'{L}u: {tw}/{ew}' for L, tw, ew in m)
        d.text((10, y), f'{name:17s} top/end wall (units) by note length: {s}', fill=(255, 255, 0) if name == 'PROPOSED'
               else (210, 210, 210), font=font(18))
        y += 26
    d.text((10, y + 6), 'Hit fill: 2.05 clamps it to the outline\'s inside + 0.75 (2.06 cut ~7 units off: 5-unit end inset); '
           'proposed = 2.05\'s reach exactly (x and y), the outline as 2.06.', fill=(210, 210, 210), font=font(18))
    y = head
    for r in rows:
        sheet.paste(r, (8, y))
        y += r.height + 10
    for zs in (zfill, zooms):
        x = 8
        for z in zs:
            sheet.paste(z, (x, y))
            x += z.width + 16
        y += zs[0].height + 16
    sheet.save(OUT)
    print(os.path.abspath(OUT), sheet.size)


if __name__ == '__main__':
    main()
