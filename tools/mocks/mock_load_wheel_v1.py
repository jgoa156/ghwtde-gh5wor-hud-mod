"""Mock (nothing built): WoR's loading screen ball centred in its ring's black hole and covering it (user 2026-12-02: "the
WOR loading screen sphere isnt exactly aligned to its black circle background, leaving some pixels to the sides").

Now (v0.48+): the ball is placed from the ring's hole measured in the 1024x512 art (RING (811.9, 139.1), radius 50 art
px, at 0.83 of it) and scaled by the art's stretch to 1280x720 (x 1.25, y 1.406): an ellipse 103.75 x 116.7 canvas
units (155.6 x 175.1 px at 1920x1080), centred at canvas (1014.88, 195.61). The hole as drawn is a circle: fit to its
dark edge (lum 45, 360 rays, residual 0.46 px) centre canvas (1013.57, 194.08), radius 88.43 px at 1920x1080 (58.95
units). So the ball is ~11 px short of the black on each side, nearly touching top and bottom, and 2 px right / 2.3 px
low.
Mock: the ball round, centred on the fitted hole, its half-alpha edge (the frames' 1.5-texel soft edge, at 0.988 of the
sprite's half size) on the hole's edge: 119.3 x 119.3 canvas units.

The loading screen is 16:9 on every screen (LoadingFill=0: side bars on ultrawide; with LoadingFill=1 the Ultrawide
Fix maps the wheel with the picture's own cover rule), so 1920x1080 here is what ultrawide shows between the bars.

usage: python tools/mock_load_wheel_v1.py <out png>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import wor_ui as U  # noqa: E402

PRE = os.path.join(os.path.dirname(_TOOLS), 'build', 'preview')
S = 1.5                                     # canvas -> px at 1920x1080
HOLE = (1013.57, 194.08, 88.43 / S)         # canvas: centre x, y, radius (fit above)
EDGE = 1.0 - 0.75 / 64                      # the wheel frames' half-alpha radius / half size (wor_ui.wheel_frames)
FRAMES = (0, 21, 42)


def scene(pos, dims, frame):
    bg = Image.open(os.path.join(PRE, 'WoR_HUD_loading.png')).convert('RGB').resize((1920, 1080), Image.LANCZOS)
    wh = Image.open(os.path.join(PRE, f'WoR_HUD_load_wheel_{frame}.png')).convert('RGBA')
    W, H = dims[0] * S, dims[1] * S
    x0, y0 = pos[0] * S - W / 2, pos[1] * S - H / 2
    # sub-pixel placement: draw at 4x, then down
    k = 4
    big = bg.resize((1920 * k, 1080 * k), Image.NEAREST)
    w4 = wh.resize((int(round(W * k)), int(round(H * k))), Image.BILINEAR)
    big.paste(w4, (int(round(x0 * k)), int(round(y0 * k))), w4)
    return big.resize((1920, 1080), Image.BOX)


def gaps(pos, dims):
    """black left between the ball's half-alpha edge and the hole's edge, px: left, right, top, bottom"""
    cx, cy, r = HOLE[0] * S, HOLE[1] * S, HOLE[2] * S
    bx, by = pos[0] * S, pos[1] * S
    rx, ry = dims[0] * S / 2 * EDGE, dims[1] * S / 2 * EDGE
    return ((bx - rx) - (cx - r), (cx + r) - (bx + rx), (by - ry) - (cy - r), (cy + r) - (by + ry))


def crop(im, label, gp):
    cx, cy = HOLE[0] * S, HOLE[1] * S
    c = im.crop((int(cx) - 120, int(cy) - 120, int(cx) + 120, int(cy) + 120)).resize((480, 480), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    r = HOLE[2] * S * 2
    for a in np.linspace(0, 2 * np.pi, 120, endpoint=False)[::2]:      # the hole's fitted edge, dashed
        p = (240 + (cx - int(cx)) * 2 + np.cos(a) * r, 240 + (cy - int(cy)) * 2 + np.sin(a) * r)
        d.point(p, fill=(255, 0, 255))
    d.rectangle([0, 0, 480, 30], fill=(0, 0, 0))
    d.text((4, 2), label, fill=(255, 255, 0))
    d.text((4, 16), 'black left (px at 1080p): L %.1f  R %.1f  T %.1f  B %.1f' % gp, fill=(255, 255, 255))
    return c


def main(out):
    now = (U.WHEEL_POS, U.WHEEL_DIMS)
    side = 2 * HOLE[2] / EDGE
    mock = ((HOLE[0], HOLE[1]), (side, side))
    rows = []
    for f in FRAMES:
        row = Image.new('RGB', (980, 480), (90, 0, 0))
        row.paste(crop(scene(*now, f), f'NOW frame {f}: ellipse {now[1][0]:.1f} x {now[1][1]:.1f} at '
                                       f'({now[0][0]:.2f}, {now[0][1]:.2f})', gaps(*now)), (0, 0))
        row.paste(crop(scene(*mock, f), f'MOCK frame {f}: round {side:.1f} x {side:.1f} at '
                                        f'({mock[0][0]:.2f}, {mock[0][1]:.2f})', gaps(*mock)), (500, 0))
        rows.append(row)
    full = scene(*mock, 0).resize((980, 551), Image.LANCZOS)
    H = sum(r.height + 8 for r in rows) + full.height + 40
    sheet = Image.new('RGB', (980, H), (90, 0, 0))
    d = ImageDraw.Draw(sheet)
    d.text((6, 6), 'mock_load_wheel_v1: the WoR loading ball in its ring\'s black hole (1920x1080 = the 16:9 picture; '
                   'magenta = the hole\'s fitted edge), 2x', fill=(255, 255, 255))
    y = 24
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + 8
    sheet.paste(full, (0, y))
    sheet.save(out)
    print(out, sheet.size, 'now gaps', [round(g, 2) for g in gaps(*now)], 'mock gaps', [round(g, 2) for g in gaps(*mock)])


if __name__ == '__main__':
    main(sys.argv[1])
