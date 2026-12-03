"""Mock (nothing built): two ultrawide fixes on run band-20261202-131848 (2.16c, 3g1v, 2560x1080).

1. Drum kick hit misaligned on the 3-highway layout. The DE's guitarevent_kick_drum_hit_note puts two 2D particle
   systems at (640, 630) in gem_container<p>. Our 3-highway theme scales each gem container's x by K3 = 0.915 about the
   highway centre (wor_battle: Scale.x K3, Pos.x + 640 (1 - K3)); the engine's 2D particles take the container's Pos but
   not its Scale, so they land 640 (1 - K3) = 54.4 units right (px 1361.6 vs 1280) and 1 / K3 wider. Measured: the
   spikes px ~1120..1607 (centre ~1363), the ellipse's right end (the ring) outside the right rail. Fix (plugin, the
   Create2DParticleSystem hook we have): a particle system parented inside gem_container<p> gets pos.x and its start /
   end scale x times the container's world Scale.x (pos at config +0x00, parent +0x48). Same shift for the DE's other
   gem-container particles there: note-hit smoke and sparks (GuitarEvent_ExplodeGem), drum accents, star-phrase stars.
   Mock: the effect layer (t059 minus t054, the same pads unlit) moved back by 54.4 units and narrowed by K3.

2. Vocal star power glows on ultrawide (polish 4.2). The plugin (uw_glow_widen) stretches each glow from its left end
   so its BOX ends at canvas 1453.3 (40 short of the edge); WoR's fade inside the texture (alpha 0 at u ~0.97) then
   ends the glow at px ~2420, and the glow under the lyrics still starts at its 16:9 place (canvas 96, px ~560) while
   the lines and the lyric band run 0..2560. Variants: A the add-on's full-width stretch of the lines (x' = 640 +
   (x - 640) 4/3; the top glow keeps its start at the now line); B the boxes end at the screen edges (the under-lyrics
   glow spans the whole strip, the top one from the now line), so WoR's fade ends at the edge.

usage: python tools/mock_kick_glow_v1.py <run dir> <out png>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))

PREVIEW = os.path.join(os.path.dirname(_TOOLS), 'build', 'preview')
EXT = (2560 / 1080 * 720 - 1280) / 2           # 213.33 canvas units each side
K3 = 0.915
GLOWS = {   # texture, 16:9 box (wor_vocals SP_GLOW_BOX / SP_LOW_BOX), current ultrawide x scale (run 131848 log)
    'top': ('WoR_HUD_vsp_glow', (386.0, 38.0, 1272.0, 102.0), 1.205),
    'low': ('WoR_HUD_vsp_glow2', (96.0, 198.0, 1264.0, 230.0), 1.162),
}


def px(cx):
    return cx * 1.5 + 320.0


def glow_layer(name, x0, x1, y0, y1):
    """additive contribution (rgb x alpha) of a glow sprite over canvas x0..x1, rows y0..y1 (drawn 0.7 high)"""
    tex = Image.open(os.path.join(PREVIEW, name + '.png')).convert('RGBA')
    X0, X1 = px(x0), px(x1)
    Y0 = (y0 - 0.7) * 1.5
    w, h = int(round(X1 - X0)), int(round((y1 - y0) * 1.5))
    a = np.asarray(tex.resize((w, h), Image.BILINEAR)).astype(float)
    out = np.zeros((1080, 2560 + 2 * w, 3))
    xs = int(round(X0)) + w                       # padded so boxes off screen are fine
    ys = int(round(Y0))
    out[ys:ys + h, xs:xs + w] = a[..., :3] * (a[..., 3:] / 255.0)
    return out[:, w:w + 2560]


def boxes(variant):
    r = {}
    for k, (name, (x0, y0, x1, y1), sx) in GLOWS.items():
        if variant == 'now':
            r[k] = (name, x0, x0 + (x1 - x0) * sx, y0, y1)
        elif variant == 'A':
            f = lambda x: 640.0 + (x - 640.0) * (1280.0 + 2 * EXT) / 1280.0   # noqa: E731
            r[k] = (name, x0 if k == 'top' else f(x0), f(x1), y0, y1)
        else:
            r[k] = (name, x0 if k == 'top' else -EXT, 1280.0 + EXT, y0, y1)
    return r


def strip(a, variant, base_now):
    out = a.copy()
    if variant != 'now':
        for (n0, *b0), (n1, *b1) in zip(boxes('now').values(), boxes(variant).values()):
            out = out - glow_layer(n0, *b0) + glow_layer(n1, *b1)
    return np.clip(out, 0, 255)


def label(im, text, y=4):
    d = ImageDraw.Draw(im)
    d.rectangle([0, y - 2, 8 + 7 * len(text), y + 12], fill=(0, 0, 0))
    d.text((4, y), text, fill=(255, 255, 0))


def ruler(im, x0, x1, scale, step=100, y=0):
    d = ImageDraw.Draw(im)
    for x in range(int(x0 // step * step), int(x1) + 1, step):
        if x < x0:
            continue
        X = (x - x0) * scale
        d.line([(X, y), (X, y + 8)], fill=(200, 200, 200))
        d.text((X + 2, y + 8), str(x), fill=(200, 200, 200))


def main(run, out_png):
    cur = np.asarray(Image.open(os.path.join(run, '3g1v_t059.png')).convert('RGB')).astype(float)
    ref = np.asarray(Image.open(os.path.join(run, '3g1v_t054.png')).convert('RGB')).astype(float)
    rows = []
    # --- 2. glows: the vocal strip, px 0..2560 x 0..420 at 0.5
    for v, text in (('now', '4.2 NOW (2.16d, t059): glows fade out by px ~2420; the one under the lyrics starts at px ~560'),
                    ('A', 'MOCK A: the lines\' full-width stretch (top from the now line to canvas 1482.7, under -85.3..1472)'),
                    ('B', 'MOCK B: to the screen edges (top from the now line to 1493.3, under -213.3..1493.3)')):
        s = Image.fromarray(strip(cur, v, None)[0:420].astype(np.uint8)).resize((1280, 210), Image.LANCZOS)
        im = Image.new('RGB', (1280, 250), (0, 0, 0))
        im.paste(s, (0, 40))
        ruler(im, 0, 2560, 0.5, 200, 16)
        label(im, text, 2)
        rows.append(im)
    # --- 1. kick: the measured spike span now (both runs' frames agree: px ~1120..1607) and where the fix puts it (the
    # same span about the highway centre, K3 as wide); the ring is the ellipse particle's right end, 1 / K3 too wide
    x0, x1, y0, y1 = 1000, 1640, 850, 1000
    c_now, c_new = px(640.0 + 640.0 * (1 - K3)), px(640.0)
    span_now = (1120.0, 1607.0)
    half = (span_now[1] - span_now[0]) / 2 * K3
    span_new = (c_new - half, c_new + half)
    S = 2
    for run_dir, t in ((run, 't059'), (os.path.join(os.path.dirname(run), 'band-20261202-121532'), 't105')):
        arr = np.asarray(Image.open(os.path.join(run_dir, f'3g1v_{t}.png')).convert('RGB'))[y0:y1, x0:x1]
        im = Image.fromarray(arr).resize(((x1 - x0) * S, (y1 - y0) * S), Image.LANCZOS)
        can = Image.new('RGB', (1280, (y1 - y0) * S + 100), (0, 0, 0))
        can.paste(im, (0, 40))
        d = ImageDraw.Draw(can)
        X = lambda v: (v - x0) * S   # noqa: E731
        yb = 40 + (y1 - y0) * S
        d.line([(X(c_new), 40), (X(c_new), yb)], fill=(255, 0, 255), width=1)
        d.line([(X(c_now), 40), (X(c_now), yb)], fill=(255, 255, 0), width=1)
        for (a0, a1), col, yy, txt in ((span_now, (255, 255, 0), yb + 10, f'now: px {span_now[0]:.0f}..{span_now[1]:.0f}, centre {c_now:.0f}'),
                                       (span_new, (0, 255, 0), yb + 44, f'fix: px {span_new[0]:.0f}..{span_new[1]:.0f}, centre {c_new:.0f} (the pads: ~1050..1505)')):
            d.line([(X(a0), yy), (X(a1), yy)], fill=col, width=3)
            d.line([(X(a0), yy - 6), (X(a0), yy + 6)], fill=col, width=3)
            d.line([(X(a1), yy - 6), (X(a1), yy + 6)], fill=col, width=3)
            d.text((X(a0) + 6, yy + 6), txt, fill=col)
        ruler(can, x0, x1, S, 100, 16)
        label(can, f'KICK {os.path.basename(run_dir)[-6:]} {t}: the DE\'s kick particles (spikes + ellipse ring), shifted right '
                   f'and too wide; magenta = highway centre, yellow = their centre now', 2)
        rows.append(can)
    H = sum(r.height for r in rows) + 6 * len(rows)
    sheet = Image.new('RGB', (1280, H), (90, 0, 0))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + 6
    sheet.save(out_png)
    print(out_png, sheet.size)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
