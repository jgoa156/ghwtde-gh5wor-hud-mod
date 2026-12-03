"""Mock: the star power star blurrier (user 2026-11-11 on the 2.10 run: "the star needs to be blurrier").

Fit (our Star03 texture rotated / placed / gaussian-blurred + gain, against a crop at 1 px a unit, the line's columns and
its glow (per column, from the rows above / below the star) taken out):
- 2.10 game (run band-20261111-030401's video): sigma 0.1-0.2 units, size 35.8 (= the sprite: the fit holds), gain ~155;
- WoR m073 at our size (35.84): sigma 5.6 units, gain ~520 (free size: 24 units, sigma 5.9). WoR's highway lines are as
  sharp as ours in the same video (2.08 check), so the star's softness is WoR's own, not the capture's.
Variants (blur in units on screen): B keeps the star's light (a blur spreads it); C is the one-blur fit with WoR's light
(a blob: WoR's star stays star-shaped, so it is a soft star + a wide glow of it, D / E, WoR's light in all).

usage: python tools/mock_star_blur_v1.py <run with 3g1v.mkv> <folder with wor_mic/>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

RUN, REF = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], RUN, REF]
_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import mock_line_cal_v2 as L2  # noqa: E402
import star_spin as ss  # noqa: E402
import wor_vocals as wv  # noqa: E402

OUT = os.path.join(_TOOLS, '..', 'docs', 'mocks', 'mock_star_blur_v1.png')
U = 1.5
TEX = np.asarray(wv._star().getchannel('A')).astype(float) / 255
# (name, [(blur units, light x 2.10's), ...]): one or two layers of the star (a soft star + a wide glow copy of it)
VARIANTS = [('A: 2.10 (sharp)', [(0.0, 1.0)]),
            ('B: blur 1.5 units', [(1.5, 1.0)]),
            ('C: one blur, WoR fit (5.6 units, x3.3)', [(5.6, 3.3)]),
            ('D: soft star 1.5 (x1.3) + glow 5 (x2.0)', [(1.5, 1.3), (5.0, 2.0)]),
            ('E: soft star 2.5 (x1.3) + glow 6 (x2.0)', [(2.5, 1.3), (6.0, 2.0)])]


def star_layer(shape, ang, cx, cy, size_px, sigma_px):
    h, w = shape
    yy, xx = np.mgrid[:h, :w].astype(float)
    th = np.radians(ang)
    k = 64.0 / size_px
    acc = np.zeros((h, w))
    for dy in (-0.375, -0.125, 0.125, 0.375):
        for dx in (-0.375, -0.125, 0.125, 0.375):
            uu = (xx + 0.5 + dx - cx) * np.cos(th) + (yy + 0.5 + dy - cy) * np.sin(th)
            vv = -(xx + 0.5 + dx - cx) * np.sin(th) + (yy + 0.5 + dy - cy) * np.cos(th)
            acc += ndimage.map_coordinates(TEX, [vv * k + 31.5, uu * k + 31.5], order=1, mode='constant')
    a = acc / 16
    return ndimage.gaussian_filter(a, sigma_px) if sigma_px > 0 else a


def main():
    bg = tuple(v * wv.SP_BG_A for v in wv.SP_BG_RGB)
    halo = dict(rgb=wv.NOW_HALO_RGB, width=wv.NOW_HALO_W, prof=wv.NOW_HALO_PROF)
    line = L2.render(wv.NOW_SP_CORE, wv.NOW_SP_GLOW, 13, wv.NOW_ZIG['sp'], halo, 0.3, bg=bg)
    h, w = line.shape[:2]

    def tile(a, text, k=3):
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        im = im.resize((int(im.width * k), int(im.height * k)), Image.NEAREST)
        out = Image.new('RGB', (im.width, im.height + 30), (24, 24, 24))
        out.paste(im, (0, 30))
        ImageDraw.Draw(out).text((6, 6), text, fill=(255, 255, 90))
        return out

    wor = Image.open(os.path.join(REF, 'wor_mic', 'm073.png')).convert('RGB').crop((365, 512, 445, 582))
    wor = np.asarray(wor.resize((w, h), Image.LANCZOS)).astype(float)
    game = ss.frames(os.path.join(RUN, '3g1v.mkv'), 20.1, 20.15)[0]
    tiles = [tile(wor, 'WoR m073 (720p, scaled)'), tile(game, '2.10 GAME (video)')]
    # (row 1: WoR | game | A; row 2: B | C; row 3: D | E)
    for name, layers in VARIANTS:
        a = line.copy()
        for sg, gain in layers:
            s = star_layer((h, w), 22.0, 60.3, 52.0, 64 * wv.STAR_SCALE * U, sg * U)
            a = a + s[..., None] * np.array(wv.STAR_RGB, float)[None, None, :] * gain
        tiles.append(tile(a, name))
    per = 3
    W = per * (tiles[0].width + 10) + 10
    rows = [tiles[:3], tiles[3:5], tiles[5:]]
    H = 60 + sum(t[0].height + 14 for t in rows)
    sheet = Image.new('RGB', (W, H), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), 'mock_star_blur_v1: the star power star, blur variants over the 2.10 line (1.5 px a unit, 3x)', fill=(255, 255, 255))
    d.text((10, 26), 'fit: 2.10 game blur 0.1-0.2 units, light ~155; WoR m073 at our size blur 5.6 units, light ~520 (x3.3). '
                     'B keeps our light; C-E carry the WoR fit light (x3.3): one blur, or a soft star + a glow of it', fill=(255, 255, 255))
    y = 50
    for r in rows:
        x = 10
        for t in r:
            sheet.paste(t, (x, y))
            x += t.width + 10
        y += r[0].height + 14
    sheet.save(OUT)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
