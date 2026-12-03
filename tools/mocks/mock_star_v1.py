"""Mock: the star power star on the now line (user 2026-11-11: "spinning star kinda looks like shit btw, it has really few
frames when spinning and it looks kinda distorted? not sure if it actually matches? maybe more blue too?").

Findings (2.08):
- texture: wor_vocals._star took Star03's inner fill out by subtracting 63 from EVERY pixel, which also deleted the
  star's soft outer glow (all < 63): a thin, aliased, uneven stroke is left (the "distorted" look). Proposed: only the
  flat inside (flood-filled from the centre) is taken out; the stroke and its glow stay.
- spin: the DE's emitter gives each star a random start angle (spread 360) and a random spin in -500..+500 deg/s; since
  2.05 a new star replaces the old one every 0.5 s, so twice a second the star jumps to a new angle and a new speed
  (some nearly still, some 500 deg/s). Proposed: one fixed spin, STAR_SPIN deg/s, start angle 0: 0.5 s x 288 = 144 deg =
  2 x 72 (the 5-point star's symmetry), so each new star takes over exactly where the last one ended: a seamless spin.
- colour: WoR's star (m073, its brightest 10 %, over WoR's line and blue highway) 48,214,254: bluer than cyan; ours
  (2.08 frames) ~100,255,255. Proposed: the particle colour solved so the same measure over the 2.09 line (mock_line_cal_v2:
  calibrated line, SP halo, blue highway) is WoR's.

usage: python tools/mock_star_v1.py <2.08 run folder> <scratchpad with wor_mic/>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import mock_line_cal_v2 as L2  # noqa: E402  (argv: run, scratchpad)
import wor_vocals as wv  # noqa: E402

RUN, REF = L2.RUN, L2.REF
OUT = os.path.join(_TOOLS, '..', 'docs', 'mocks', 'mock_star_v1.png')
U = 1.5
STAR_PX = 64 * wv.STAR_SCALE * U          # on screen (2560x1080): the particle is its texture's size x its scale
WOR_STAR = (48, 214, 254)
STAR_SPIN, STAR_LIFE = 288.0, 0.5


def star_tex_new():
    """Star03 with only its flat inside taken out (flood fill from the centre over the fill's level), glow kept; 64 x 64"""
    src = Image.open(wv.STAR_SRC).convert('L')
    a = np.asarray(src).astype(float)
    h, w = a.shape
    inside = np.zeros_like(a, bool)
    stack = [(h // 2, w // 2)]
    while stack:
        y, x = stack.pop()
        if 0 <= y < h and 0 <= x < w and not inside[y, x] and a[y, x] <= 72:
            inside[y, x] = True
            stack += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    out = a.copy()
    out[inside] = 0.0
    # the stroke's inner edge: the fill level taken off where the stroke meets the inside (no step)
    edge = np.zeros_like(inside)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            edge |= np.roll(np.roll(inside, dy, 0), dx, 1)
    ring = edge & ~inside
    out[ring] = np.clip(a[ring] - 63, 0, 255) * 255 / 192
    lum = Image.fromarray(out.clip(0, 255).astype(np.uint8)).resize((64, 64), Image.LANCZOS)
    return Image.merge('RGBA', [Image.new('L', lum.size, 255)] * 3 + [lum])


def draw_star(bg, tex, rgb, angle, cx, cy):
    """the particle over bg (float rgb array): Add, colour x texture alpha, rotated, STAR_PX across"""
    al = tex.getchannel('A').rotate(angle, resample=Image.BICUBIC)
    n = int(round(STAR_PX))
    al = np.asarray(al.resize((n, n), Image.BILINEAR)).astype(float) / 255
    x0, y0 = int(round(cx - n / 2)), int(round(cy - n / 2))
    out = bg.copy()
    out[y0:y0 + n, x0:x0 + n] += al[..., None] * np.array(rgb, float)[None, None, :]
    return out.clip(0, 255)


def sp_line_bg(seed=11):
    """the 2.09 star power line (calibrated colours, zigzag, SP halo) over the blue highway, 120 x 105 px"""
    halo = dict(rgb=wv.NOW_HALO_RGB, width=wv.NOW_HALO_W, prof=wv.NOW_HALO_PROF)
    bg = tuple(v * wv.SP_BG_A for v in wv.SP_BG_RGB)
    return L2.render(wv.NOW_SP_CORE, wv.NOW_SP_GLOW, seed, wv.NOW_ZIG['sp'], halo, 0.3, bg=bg)


def measure(a):
    """the WoR star measure: median of the brightest 10 % of the star's box"""
    c = a[30:80, 33:88]
    lum = c.sum(2)
    return np.median(c[lum >= np.percentile(lum, 90)], 0)


def solve_rgb(tex):
    rgb = np.array([40.0, 110.0, 160.0])
    for _ in range(12):
        m = np.median([measure(draw_star(sp_line_bg(s), tex, rgb, ang, 60.3, 55)) for s in (11, 13) for ang in (0, 20, 40)], 0)
        for ch in range(3):
            rgb[ch] *= (WOR_STAR[ch] / max(1.0, m[ch])) ** 0.8 if m[ch] < 254 or WOR_STAR[ch] < 250 else 1.0
        rgb = rgb.clip(0, 255)
    return tuple(int(round(v)) for v in rgb), m


def angles_208(t, rnd):
    """the 2.08 star's angle at time t: a new star every STAR_LIFE s, random start angle and spin in -500..500"""
    k = int(t // STAR_LIFE)
    r = np.random.RandomState(1000 + k)
    a0, w = r.uniform(0, 360), r.uniform(-500, 500)
    return a0 + w * (t - k * STAR_LIFE)


def main():
    old_tex, new_tex = wv._star(), star_tex_new()
    new_rgb, m = solve_rgb(new_tex)
    old_rgb = (64, 128, 128)
    print('proposed star rgb', new_rgb, '-> measure', m.astype(int), 'WoR', WOR_STAR)

    def tile(a, text, k=3):
        im = Image.fromarray(a.astype(np.uint8))
        im = im.resize((im.width * k, im.height * k), Image.NEAREST)
        out = Image.new('RGB', (im.width, im.height + 34), (24, 24, 24))
        out.paste(im, (0, 34))
        ImageDraw.Draw(out).text((6, 4), text, fill=(255, 255, 90))
        return out

    def tex_tile(t, text):
        a = np.asarray(t.getchannel('A').convert('RGB')).astype(float)
        return tile(a, text, 5)

    wor = np.asarray(Image.open(os.path.join(REF, 'wor_mic', 'm073.png')).convert('RGB')).astype(float)[505:600, 335:415]
    wor = np.asarray(Image.fromarray(wor.astype(np.uint8)).resize((120, 143), Image.LANCZOS)).astype(float)[19:124]
    run = np.asarray(Image.open(os.path.join(RUN, '3g1v_t134.png')).convert('RGB').crop((869, 120, 989, 225))).astype(float)
    bg08 = L2.render((110, 235, 245), (0, 200, 215), 11, None, L2.HALO_208, 0.3, 0.32)
    row1 = [tile(wor, 'WoR m073'), tile(run, '2.08 GAME (t134)'),
            tile(draw_star(bg08, old_tex, old_rgb, 17, 60.3, 55), '2.08 model'),
            tile(draw_star(sp_line_bg(), new_tex, new_rgb, 17, 60.3, 55), f'PROPOSED {new_rgb}')]
    src_l = Image.open(wv.STAR_SRC).convert('L').resize((64, 64), Image.LANCZOS)
    row2 = [tex_tile(Image.merge('RGBA', [src_l] * 4), 'WoR Star03 (source)'),
            tex_tile(old_tex, '2.08 texture: glow cut off'), tex_tile(new_tex, 'PROPOSED: inside out, glow kept')]
    # spin timelines: 1.5 s at 20 samples a second, the star alone (a strip)
    n = 30
    strip_old = np.zeros((60, 60 * n, 3))
    strip_new = np.zeros((60, 60 * n, 3))
    for i in range(n):
        t = i / 20.0
        a_old = angles_208(t, None)
        a_new = (STAR_SPIN * (t % STAR_LIFE)) % 360
        cell = np.zeros((60, 60, 3))
        strip_old[:, i * 60:(i + 1) * 60] = draw_star(cell, old_tex, (128, 255, 255), a_old, 30, 30)
        strip_new[:, i * 60:(i + 1) * 60] = draw_star(cell, new_tex, tuple(min(255, v * 1.6) for v in new_rgb), a_new, 30, 30)
    for k in range(1, int(1.5 / STAR_LIFE) + 1):     # a new star (every STAR_LIFE s): red tick
        x = int(k * STAR_LIFE * 20) * 60
        strip_old[:4, x - 2:x + 2] = (255, 60, 60)
        strip_new[:4, x - 2:x + 2] = (255, 60, 60)
    rows = [row1, row2]
    W = max(sum(t.width for t in r) for r in rows) + 50
    W = max(W, strip_old.shape[1] // 2 + 20)
    strips = [(strip_old, f'2.08 spin, 1.5 s at 20 samples/s (red: a new star every {STAR_LIFE} s, random angle and spin -500..500 deg/s)'),
              (strip_new, f'PROPOSED spin: {STAR_SPIN:.0f} deg/s, start angle 0 (0.5 s x {STAR_SPIN:.0f} = 144 deg = 2 x 72: the next star takes over seamlessly)')]
    H = sum(max(t.height for t in r) for r in rows) + 2 * (strip_old.shape[0] // 2 * 1 + 60) + 160
    sheet = Image.new('RGB', (W, H), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), 'mock_star_v1: the star power star (1.5 px a unit, 3x; textures 5x)', fill=(255, 255, 255))
    d.text((10, 26), f'colour {old_rgb} -> {new_rgb} (WoR m073 brightest 10 %: {WOR_STAR}; proposed over the 2.09 line '
                     f'{tuple(int(v) for v in m)}); texture glow kept; spin fixed {STAR_SPIN:.0f} deg/s, seamless', fill=(255, 255, 255))
    y = 50
    for r in rows:
        x = 10
        for t in r:
            sheet.paste(t, (x, y))
            x += t.width + 10
        y += max(t.height for t in r) + 14
    for a, text in strips:
        im = Image.fromarray(a.astype(np.uint8)).resize((a.shape[1] // 2, a.shape[0] // 2), Image.LANCZOS)
        d.text((10, y), text, fill=(230, 230, 230))
        sheet.paste(im, (10, y + 18))
        y += im.height + 40
    sheet.save(OUT)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
