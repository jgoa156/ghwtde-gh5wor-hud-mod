"""Mocks for the WoR polish list (docs/HANDOFF.md section 4; user 2026-12-02: "Mock all four" groups, 4.1 "saturated
cyan"). Each row: WoR | ours now | MOCK, on the 720p canvas (1 canvas unit = 1 px): our 2560x1080 frames cropped to the
16:9 canvas (x 320..2240) and scaled 1 / 1.5. Nothing here is built; each group needs approval first.

  1  vocal strip effects: 4.1 star power glow saturated cyan, 4.3 now line glow, 4.4 strip under the top line + 4.5
     lines (over a venue: our test venue is black), 4.6 phrase markers
  2  notes, fill, lyrics: 4.8 note outline, 4.9 sung fill glow, 4.10 star power fill, 4.12 / 4.13 lyric colours, 4.14
     lyric band shading
  3  meter box, score, streak: 4.15 / 4.16 meter box, 4.17 score digits, 4.18 streak digits
  4  guitar highways: 4.19 star power halo, 4.20 surface

usage: python tools/mock_polish_v1.py <our run dir (2.14, 3g1v)> <dir with WoR 720p frames> <out dir>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
from mock_wor_check_v1 import label_rows  # noqa: E402


def ours(run, t):
    im = Image.open(os.path.join(run, f'3g1v_t{t:03d}.png')).convert('RGB').crop((320, 0, 2240, 1080))
    return np.asarray(im.resize((1280, 720), Image.LANCZOS)).astype(float)


def wor(d, name):
    return np.asarray(Image.open(os.path.join(d, name)).convert('RGB')).astype(float)


def zoom(a, k):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return np.asarray(im.resize((im.width * k, im.height * k), Image.NEAREST)).astype(float)


def side(*ims, gap=6):
    h = max(i.shape[0] for i in ims)
    out = []
    for i, a in enumerate(ims):
        if i:
            out.append(np.full((h, gap, 3), (90.0, 0, 0)))
        out.append(np.pad(a, ((0, h - a.shape[0]), (0, 0), (0, 0))))
    return np.concatenate(out, 1)


# ------------------------------------------------------------------ 1. vocal strip effects
NOW_X = 405.8          # our now line (3g1v canvas x; WoR's 404.9)
TOP_Y, BOT_Y = 66, 167  # the strip's lines (3g1v canvas rows: top line's bright row, bottom's)
SP_CYAN = np.array([43.0, 255.0, 250.0])   # 4.1: WoR's vocalist-only glow hue (under the lyrics 17-56, 231-248, 218-255)
SP_GAIN = {'top': 1.0, 'low': 1.24}        # its strength vs ours (under the lyrics: G 240 vs our mint's 193)


def _glow_layer(tex, box):
    """our additive glow sprite (wor_vocals texture over its canvas box, drawn 0.7 high like every sprite): rgb, alpha"""
    x0, y0, x1, y1 = box
    w, h = int(round(x1 - x0)), int(round(y1 - y0))
    a = np.asarray(tex.resize((w, h), Image.BILINEAR)).astype(float)
    rgb = np.zeros((720, 1280, 3))
    al = np.zeros((720, 1280))
    ty = int(round(y0 - 0.7))
    rgb[ty:ty + h, int(x0):int(x0) + w] = a[..., :3]
    al[ty:ty + h, int(x0):int(x0) + w] = a[..., 3] / 255.0
    return rgb, al


def sp_glow_cyan(o):
    """4.1: our two star power glows re-coloured to WoR's saturated cyan (same shape, the low one 1.24x as strong)"""
    import wor_vocals as V
    out = o.copy()
    for key, tex, box in (('top', V._sp_glow(False), V.SP_GLOW_BOX_212), ('low', V._sp_low_glow(False), V.SP_LOW_BOX)):
        rgb, al = _glow_layer(tex, box)
        old = rgb * al[..., None]
        new = SP_CYAN[None, None, :] * np.clip(al * SP_GAIN[key], 0, 1)[..., None]
        out = out - old + new
    return np.clip(out, 0, 255)


# 4.3: WoR's now line glow / ours, by signed distance from the line (negative = trailing, left), green above the strip
NOW_GAIN = ((-16, 1.0), (-14, 1.45), (-12, 1.53), (-9, 1.75), (-6, 1.63), (-4, 1.57), (-1.5, 1.18), (1.5, 1.18),
            (2, 2.8), (3, 2.8), (4, 2.3), (6, 1.6), (8, 1.0))


def now_glow(o):
    out = o.copy()
    xs = np.arange(1280) - NOW_X
    g = np.interp(xs, [d for d, _ in NOW_GAIN], [k for _, k in NOW_GAIN], left=1.0, right=1.0)
    rows = slice(TOP_Y + 4, BOT_Y - 3)
    r = out[rows]
    ex = np.clip(r[..., 1] - np.maximum(r[..., 0], r[..., 2]), 0, None)   # the green glow over the dark strip
    r[..., 1] += (g[None, :] - 1.0) * ex
    core = (np.abs(xs) < 1.5)[None, :] & (ex > 30) & (r[..., 0] < 60)       # WoR's core is pure green: no white tint
    r[..., 0] = np.where(core, 0.0, r[..., 0])
    r[..., 2] = np.where(core, 0.0, r[..., 2])
    out[rows] = r
    return np.clip(out, 0, 255)


# 4.4: transmission of the strip just under the top line (WoR 3g1v: 0.64 at the line -> 0.28 flat after ~13 units;
# ours flat 0.35, the 0.65 the user approved): 0.64 easing to our 0.35 over 13 units; no glow under the top line
# (ours 28 -> 4 grey over ~10 units, WoR's none); 4.5 lines 0.83x (ours carry ~20 % more light)
TRANS_TOP, TRANS_FLAT, TRANS_RUN = 0.64, 0.35, 13.0
LINE_K = 0.83


def strip_over_venue(o, venue, mock):
    """our strip composited over a venue (our venue is black: black pixels show the venue through the strip's alpha);
    the lyric band as built (2.15, mock A: rows 169..200 at 0.92, full width)"""
    h = o.shape[0]
    t = np.ones(h)
    t[TOP_Y + 2:BOT_Y - 1] = TRANS_FLAT
    if mock:
        dy = np.arange(TOP_Y + 2, BOT_Y - 1) - (TOP_Y + 2)
        t[TOP_Y + 2:BOT_Y - 1] = TRANS_FLAT + (TRANS_TOP - TRANS_FLAT) * np.clip(1 - dy / TRANS_RUN, 0, 1) ** 1.5
    t[169:201] *= 1 - 0.92
    a = o.copy()
    if mock:
        # no glow under the top line: the dim grey rows below its bright rows (notes and the now line stay)
        r = a[TOP_Y + 3:TOP_Y + 14]
        grey = (r.max(2) < 40) & (r.max(2) - r.min(2) < 12)
        r[grey] = 0.0
        for y0, y1 in ((TOP_Y - 3, TOP_Y + 4), (BOT_Y - 2, BOT_Y + 6)):
            seg = a[y0:y1]
            line = (seg.min(2) > 25) & (seg.max(2) - seg.min(2) < 40)          # the grey line pixels, not notes
            seg[line] *= LINE_K
    bg = a.max(2) <= 22
    return np.where(bg[..., None], venue * t[:, None, None] + a, a)


# 4.6: phrase markers: ours grey ~50 (t175 x 916..923), a cap over the top line, a soft start to ~row 80, ending at the
# bottom line; WoR's grey 54-60, no cap, a hard start at row 72, a 6-unit fade ending at 165
PM_GREY, PM_START, PM_END, PM_FADE = 57.0, 72, 165, 6


def phrase_marker(o, x0, x1, clear=12):
    """ours away (its columns from `clear` units to the left, where the strip has no marker), WoR's drawn in"""
    out = o.copy()
    out[TOP_Y - 14:BOT_Y + 8, x0:x1] = o[TOP_Y - 14:BOT_Y + 8, x0 - clear:x1 - clear]
    ys = np.arange(PM_START, PM_END)
    v = PM_GREY * np.clip((PM_END - ys) / PM_FADE, 0, 1)
    out[PM_START:PM_END, x0:x1] = np.maximum(out[PM_START:PM_END, x0:x1], v[:, None, None])
    return out


def sheet_1(run, wd):
    rows = []
    w = wor(wd, 'band_149.png')
    o = ours(run, 175)
    crop = lambda a: a[0:240]
    rows += [('4.1 WoR band 149 s (only the vocalist in star power): saturated cyan above the top line and under the '
              'lyrics', crop(w)),
             ('4.1 ours now (t175, star power): the 2.12 mint (from WoR frames where guitarists were in star power too)',
              crop(o)),
             ('4.1 MOCK: the same two glows in WoR\'s cyan (43,255,250), the one under the lyrics 1.24x (WoR G 240 vs '
              '193)', crop(sp_glow_cyan(o)))]
    out = [label_rows(rows)]
    # 4.3 now line, 4x (WoR over a dark venue at the line)
    w = wor(wd, 'band_120.png')
    o = ours(run, 170)
    zw = lambda a, cx: zoom(a[TOP_Y - 8:BOT_Y + 8, int(cx) - 30:int(cx) + 30], 4)
    rows = [('4.3 now line 4x: WoR band 120 s | ours t170 | MOCK (glow x1.6 trailing, x2.3-2.8 leading, core x1.18 '
             'pure green)', side(zw(w, 404.9), zw(o, NOW_X), zw(now_glow(o), NOW_X)))]
    out.append(label_rows(rows))
    # 4.4 / 4.5 over a venue (a WoR results-screen frame, blurred: a bright, even venue), the top line's rows 2x
    ven = np.asarray(Image.open(os.path.join(wd, 'band_306.png')).convert('RGB').resize((1280, 720))).astype(float)
    ven = ndimage.gaussian_filter(ven, (2, 2, 0))
    o = ours(run, 170)
    w = wor(wd, 'band_250.png')
    crop = lambda a: zoom(a[TOP_Y - 16:TOP_Y + 40, 560:1180], 2)
    rows = [('4.4 / 4.5 WoR band 250 s, 2x (bright venue, no star power): more venue shows just under the top line; '
             'no grey glow under it', crop(w)),
            ('4.4 / 4.5 ours now over a venue, 2x: flat 0.65, a grey glow under the top line', crop(strip_over_venue(o, ven, False))),
            ('4.4 / 4.5 MOCK, 2x: transmission 0.64 -> our 0.35 over the first 13 units under the top line, its grey '
             'glow gone, both lines 0.83x', crop(strip_over_venue(o, ven, True)))]
    out.append(label_rows(rows))
    # 4.6 phrase markers, 4x
    w = wor(wd, 'band_231.5.png')
    o = ours(run, 175)
    zp = lambda a, cx: zoom(a[TOP_Y - 14:BOT_Y + 8, cx - 20:cx + 20], 4)
    rows = [('4.6 phrase marker 4x: WoR band 231.5 s | ours t175 | MOCK (grey 57, no cap, hard start at row 72, 6-unit '
             'fade to 165)', side(zp(w, 752), zp(o, 920), zp(phrase_marker(o, 916, 924), 920)))]
    out.append(label_rows(rows))
    return stack(out)


# ------------------------------------------------------------------ 2. notes, fill, lyrics
NOTE_RGB = np.array([255.0, 248.0, 50.0])     # 4.8: WoR's outline colour (ours 244,228,37)
FILL_RGB = np.array([253.0, 231.0, 9.0])      # the sung fill (wor_vocals.PAINT_RGB, WoR's core)


def yellow(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 90) & (g > 70) & (r - b > 60) & (g - b > 40)


def note_outline(o, rows=(TOP_Y + 4, BOT_Y - 3), x0=NOW_X + 8):
    """4.8: the unsung outlines (right of the now line) as WoR's, by the measured cross-sections (28 WoR / 15 of our
    notes): inside the wall brighter (1 unit in: ours 193 -> WoR 249, 2 units: 92 -> 135, so the wall is ~1 unit
    thicker inward), the core a 255 plateau (ours peaks 244), outside less haze (3 / 4 / 5 units out: 121 / 66 / 24 ->
    99 / 56 / 14), WoR's yellow (255,248,50)"""
    out = o.copy()
    y0, y1 = rows
    r = out[y0:y1, int(x0):]
    lum = r.max(2)
    core = yellow(r) & (lum > 150)
    filled = ndimage.binary_fill_holes(core)
    near = ndimage.binary_dilation(core, iterations=6)
    inside = filled & ~core
    outside = near & ~filled
    v = lum.copy()
    v[inside] = np.interp(lum[inside], [0, 92, 193, 255], [0, 135, 249, 255])
    v[outside] = np.interp(lum[outside], [0, 24, 66, 121, 255], [0, 14, 56, 99, 255])
    v[core] = np.interp(lum[core], [150, 225, 255], [205, 255, 255])
    hit = core | inside | outside
    r[hit] = NOTE_RGB[None, :] * (v[hit] / 255.0)[:, None]
    out[y0:y1, int(x0):] = r
    return np.clip(out, 0, 255)


# 4.9: WoR's sung fill swells near the now line: glow FWHM ~28 (core ~19) over the last ~55 units behind it, easing to
# FWHM 14 (core 10) by ~100 units, then constant (ours, 2.14: the bar + a 1.6-unit glow at 0.55 all along)
def fill_swell(o):
    out = o.copy()
    y0, y1 = TOP_Y + 4, BOT_Y - 3
    r = o[y0:y1]
    solid = (r[..., 0] > 200) & (r[..., 1] > 170) & (r[..., 2] < 120)
    ys = np.arange(y0, y1, dtype=float)
    add = np.zeros_like(out)
    for x in range(int(NOW_X) - 110, int(NOW_X) + 2):
        col = np.nonzero(solid[:, x])[0]
        if len(col) < 6:
            continue
        top, bot = y0 + col.min(), y0 + col.max() + 1
        d = NOW_X - x
        t = np.clip((d - 55.0) / 45.0, 0, 1)
        fw = 28.0 + (14.0 - 28.0) * t                       # the glow's full width at half its peak, bar included
        hw = max(0.3, (fw - (bot - top)) / 2.0)             # half max this far out from the bar's edge
        sig = hw / 1.1774
        dist = np.clip(np.maximum(top - ys, ys - bot), 0, None)
        prof = np.exp(-0.5 * (dist / sig) ** 2) * (ys < top) + np.exp(-0.5 * (dist / sig) ** 2) * (ys >= bot)
        add[y0:y1, x] = FILL_RGB[None, :] * prof[:, None]
    add = ndimage.gaussian_filter(add, (0.6, 1.5, 0))            # a glow, not columns
    return np.clip(np.maximum(out, add), 0, 255)


def sp_fill_outline(o, ring=2):
    """4.10: WoR keeps the yellow outline round a star power fill (cyan inside): each cyan block left of the now line
    gets a `ring`-unit yellow border (inside its box)"""
    out = o.copy()
    y0, y1 = TOP_Y + 4, BOT_Y - 3
    r = out[y0:y1, :int(NOW_X) - 2]
    cy = (r[..., 1] > 150) & (r[..., 2] > 150) & (r[..., 0] < 120)
    lab, n = ndimage.label(cy)
    for sl in ndimage.find_objects(lab):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h < 5 or w < 4:
            continue
        box = np.zeros(cy.shape, bool)
        box[sl] = True
        inner = ndimage.binary_erosion(box, iterations=ring)
        r[box & ~inner] = NOTE_RGB
    out[y0:y1, :int(NOW_X) - 2] = r
    return out


LYRIC_K = {'upcoming': np.array([240.0, 236.0, 221.0]) / 233.0,          # 4.12: WoR's warm cream (ours 233 grey)
           'sung': np.array([93.0, 80.0, 216.0]) / np.array([118.0, 110.0, 240.0])}   # 4.13: WoR's deeper blue


def lyric_colours(o, rows=(170, 200)):
    out = o.copy()
    r = out[rows[0]:rows[1]]
    white = (r.min(2) > 60) & (r.max(2) - r.min(2) < 25)
    blue = (r[..., 2] > 80) & (r[..., 2] - r[..., 0] > 40)
    r[white] *= LYRIC_K['upcoming']
    r[blue] *= LYRIC_K['sung']
    out[rows[0]:rows[1]] = r
    return np.clip(out, 0, 255)


def lyric_band(o, venue, shaded):
    """the lyric band over a venue: 2.15 (mock A, flat 0.92, hard edges, rows 169..200) or 4.14 (WoR's shading: 0.89
    for the top 3 units easing to 0.8, a 2-unit soft bottom edge)"""
    a = np.zeros(720)
    ys = np.arange(169, 201)
    if shaded:
        a[169:201] = 0.8 + 0.09 * np.clip(1 - (ys - 172) / 10.0, 0, 1)
        a[199:203] = a[198] * np.array([0.75, 0.5, 0.25, 0.1])
    else:
        a[169:201] = 0.92
    bg = o.max(2) <= 22
    t = (1 - a)[:, None, None]
    return np.where(bg[..., None], venue * t + o, o)


def sheet_2(run, wd):
    out = []
    # 4.8 note outlines, 4x
    w = wor(wd, 'band_254.png')
    o = ours(run, 170)
    zn = lambda a, x0: zoom(a[TOP_Y + 20:TOP_Y + 70, x0:x0 + 110], 4)
    rows = [('4.8 unsung notes 4x: WoR band 254 s | ours t170 | MOCK (the wall ~1 unit thicker inward, a 255 core, less '
             'haze outside, WoR yellow 255,248,50)', side(zn(w, 660), zn(o, 455), zn(note_outline(o), 455)))]
    out.append(label_rows(rows))
    # 4.9 sung fill near the now line, 3x
    w = wor(wd, 'band_74.9.png')
    o = ours(run, 170)
    zf = lambda a, cx: zoom(a[TOP_Y + 10:BOT_Y - 5, int(cx) - 130:int(cx) + 15], 3)
    rows = [('4.9 sung fill 3x: WoR band 74.9 s | ours t170 (2.14) | MOCK (glow swells to FWHM 28 over the last 55 units '
             'before the now line, 14 by 100)', side(zf(w, 404.9), zf(o, NOW_X), zf(fill_swell(o), NOW_X)))]
    out.append(label_rows(rows))
    # 4.10 star power fill, 3x
    w = wor(wd, 'band_231.5.png')
    o = ours(run, 175)
    rows = [('4.10 star power fill 3x: WoR band 231.5 s | ours t175 | MOCK (the yellow outline kept round the cyan)',
             side(zf(w, 404.9), zf(o, NOW_X), zf(sp_fill_outline(o), NOW_X)))]
    out.append(label_rows(rows))
    # 4.12 / 4.13 lyric colours, 2x
    w = wor(wd, 'band_250.png')
    o = ours(run, 175)
    zl = lambda a: zoom(a[172:198, 100:900], 2)
    rows = [('4.12 / 4.13 lyrics 2x: WoR band 250 s: sung (93,80,216), upcoming warm cream (240,236,221)', zl(w)),
            ('ours t175: sung (118,110,240), upcoming grey (233,233,233)', zl(o)),
            ('MOCK: WoR\'s two colours', zl(lyric_colours(o)))]
    out.append(label_rows(rows))
    # 4.14 the lyric band's shading over a venue, 2x
    ven = np.asarray(Image.open(os.path.join(wd, 'band_306.png')).convert('RGB').resize((1280, 720))).astype(float)
    ven = ndimage.gaussian_filter(ven, (2, 2, 0))
    zb = lambda a: zoom(a[160:212, 300:900], 2)
    o = ours(run, 170)
    rows = [('4.14 lyric band 2x: WoR band 250 s: darker at its top, a soft bottom edge', zb(w)),
            ('2.15 as built (mock A, approved): flat 0.92, hard edges', zb(lyric_band(o, ven, False))),
            ('MOCK (would change mock A): 0.89 for the top 3 units easing to 0.8, a 2-unit soft bottom edge',
             zb(lyric_band(o, ven, True)))]
    out.append(label_rows(rows))
    return stack(out)


# ------------------------------------------------------------------ 3. meter box, score, streak
# 4.15: WoR's meter box starts at x 136.0 (ours 141.3), its right edge the same (382.0 / 382.7); its lamp strip starts
# ~4 units left of ours (145.5 / 149.3). The rim moves 5.3 left as it is, the red lamp is drawn longer.
BOX_ROWS = (26, 63)                      # the meter box (the star power tube under it, rows 63..71, stays)
BOX_L_OURS, BOX_L_WOR, LAMP_L_OURS = 141.3, 136.0, 149.3
LAMP_SEP = 176.0                         # the red lamp's right end (the first separator), unchanged
# 4.16: the box's blue border: WoR (64,71,121) (top border mean of band 120 / 250), ours (79,98,157)
BORDER_K = np.array([64.0, 71.0, 121.0]) / np.array([79.0, 98.0, 157.0])
X8_TINT = np.array([0.88, 1.0, 0.93])    # WoR's "x" of x8: grey-white (221,251,234 at its brightest); ours green
EXC_ROWS = (37, 57)                      # our EXCELLENT (WoR's: rows 38..55, 18 tall; ours 37..56, 20 tall)


def widen_box(o):
    """4.15: rows of the box warped so the left rim sits at 136.0 and the red lamp starts at ~145.3"""
    out = o.copy()
    xs = np.arange(1280, dtype=float)
    d_rim = BOX_L_OURS - BOX_L_WOR
    src = np.interp(xs, [0, BOX_L_WOR, LAMP_L_OURS - d_rim, LAMP_SEP, 1279],
                    [d_rim, BOX_L_OURS, LAMP_L_OURS, LAMP_SEP, 1279])
    y0, y1 = BOX_ROWS
    for c in range(3):
        for y in range(y0, y1):
            out[y, :, c] = np.interp(src, xs, o[y, :, c])
    return out


def box_border(o):
    """4.16: the blue border (top edge and the blue upper part of both sides) in WoR's darker, less cyan blue"""
    out = o.copy()
    y0 = BOX_ROWS[0]
    r = out[y0:46, 125:392]
    tint = np.clip((r[..., 2] - r[..., 0] - 10.0) / 40.0, 0, 1)   # how blue each pixel is
    r *= (1 - tint)[..., None] + tint[..., None] * BORDER_K[None, None, :]
    out[y0:46, 125:392] = r
    return out


def x8_grey(o, box=(242, 41, 257, 57)):
    """4.16: the "x" of x8 grey-white like WoR's (ours green)"""
    out = o.copy()
    x0, y0, x1, y1 = box
    r = out[y0:y1, x0:x1]
    g = (r[..., 1] > r[..., 0] + 15) & (r[..., 1] > 40)
    r[g] = r[g][:, 1:2] * X8_TINT[None, :]
    out[y0:y1, x0:x1] = r
    return out


def glyphs(o, rows, cols, is_glyph):
    """the text in o[rows, cols] split from the box's inside: (background per row, text layer, the text's mask)"""
    y0, y1 = rows
    x0, x1 = cols
    r = o[y0:y1, x0:x1]
    m = ndimage.binary_dilation(is_glyph(r), iterations=1)
    bg = np.stack([np.median(r[y][~m[y]], 0) if (~m[y]).sum() > 8 else np.median(r[y], 0) for y in range(y1 - y0)])
    txt = np.clip(r - bg[:, None, :], 0, None) * m[..., None]
    return bg, txt, m


def unglyph(o, rows, cols, bg, m):
    out = o.copy()
    r = out[rows[0]:rows[1], cols[0]:cols[1]]
    r[m] = np.broadcast_to(bg[:, None, :], r.shape)[m]
    return out


def excellent(o):
    """4.16: EXCELLENT 0.9 tall about its centre row (WoR's is 18 rows, ours 20). (The "dark outline" in the handoff
    doesn't hold at 8x: WoR's letters only carry the video's soft bevel, so nothing is added.)"""
    rows, cols = (EXC_ROWS[0] - 2, EXC_ROWS[1] + 2), (282, 380)
    bg, txt, m = glyphs(o, rows, cols, lambda r: (r[..., 1] > 60) & (r[..., 1] > r[..., 0] + 40))
    out = unglyph(o, rows, cols, bg, m)
    h = rows[1] - rows[0]
    cy = (EXC_ROWS[0] + EXC_ROWS[1] - 1) / 2.0 - rows[0]
    ys = np.arange(h, dtype=float)
    src = cy + (ys - cy) / 0.9
    t2 = np.zeros_like(txt)
    for x in range(txt.shape[1]):
        for c in range(3):
            t2[:, x, c] = np.interp(src, ys, txt[:, x, c], left=0, right=0)
    out[rows[0]:rows[1], cols[0]:cols[1]] += t2
    return out


def meter_box(o, which):
    m = widen_box(o)
    m = box_border(m)
    if which == 'x8':
        m = x8_grey(m)
    if which == 'exc':
        m = excellent(m)
    return np.clip(m, 0, 255)


# 4.17 / 4.18 on top of mock B (2.15: the group 13 left in 3g1v, the star 0.9x on WoR's centre). Our coordinates
# before the shift: score digits rows 254..268, right edge 1115 (1102 after it, WoR's 1101); streak rows 296..309,
# right edge 1101 (1088, WoR's 1088)
GROUP_BOX, GROUP_DX = (850, 215, 1210, 325), -13
SCORE_ROWS, SCORE_COLS, SCORE_R = (251, 272), (975, 1119), 1115.5
SCORE_DY, SCORE_KX, SCORE_GREY = -2.0, 19.0 / 17.7, 240.0 / 223.0
STREAK_ROWS, STREAK_COLS, STREAK_R = (293, 313), (1045, 1106), 1101.5
STREAK_DY, STREAK_KX = -3.7, 18.5 / 17.5
STREAK_RGB = np.array([211.0, 99.0, 38.0])    # WoR's streak digits at our brightest (band 250: top 214,94,33, mean
                                              # 172,86,36; ours 234,118,1 / 194,103,11)
LAST_3 = ((1046, 1057), 59)                   # t190 "1,253,493": its last 3 runs into the star's glow; the clean 3
                                              # four digits earlier stands in for it


def _score_glyph(r):
    return (r.max(2) > 60) & (r.max(2) - r.min(2) < 60)


def _streak_glyph(r):
    return (r[..., 0] > 80) & (r[..., 0] > r[..., 2] + 50)


def _layer(o):
    """o without its score and streak digits, and the two digit layers on a full-frame canvas"""
    from mock_wor_check_v1 import star_layer
    star = ndimage.binary_dilation(star_layer(o, 1153.1, 265.6), iterations=1)
    clean = o.copy()
    layers = []
    for rows, cols, fn in ((SCORE_ROWS, SCORE_COLS, _score_glyph), (STREAK_ROWS, STREAK_COLS, _streak_glyph)):
        bg, txt, m = glyphs(clean, rows, cols, fn)
        m &= ~star[rows[0]:rows[1], cols[0]:cols[1]]
        txt *= m[..., None]
        if fn is _score_glyph:
            (a, b), dx = LAST_3
            txt[:, a + dx - cols[0]:b + dx - cols[0]] = txt[:, a - cols[0]:b - cols[0]]
            m[:, a + dx - cols[0]:b + dx - cols[0]] |= m[:, a - cols[0]:b - cols[0]]
        clean = unglyph(clean, rows, cols, bg, m)
        L = np.zeros_like(o)
        L[rows[0]:rows[1], cols[0]:cols[1]] = txt
        layers.append(L)
    return clean, layers


def _warp(L, kx, xr, dx, dy):
    import cv2
    M = np.float32([[kx, 0, (1 - kx) * xr + dx], [0, 1, dy]])
    return cv2.warpAffine(L.astype(np.float32), M, (L.shape[1], L.shape[0]), flags=cv2.INTER_LINEAR).astype(float)


def mock_b(o, polish=False):
    """2.15 as built (mock B), or with 4.17 / 4.18 on top: the digits drawn back under the smaller star"""
    from mock_wor_check_v1 import shift_region, rescale_star, star_layer
    clean, (score, streak) = _layer(o)
    m = shift_region(clean, GROUP_BOX, GROUP_DX)
    m = rescale_star(m, 1153.1 + GROUP_DX, 265.6, 0.9, 1137.0, 264.0, 1125)
    if polish:
        score = _warp(score, SCORE_KX, SCORE_R, GROUP_DX, SCORE_DY) * SCORE_GREY
        s = _warp(streak, STREAK_KX, STREAK_R, GROUP_DX, STREAK_DY)
        streak = STREAK_RGB[None, None, :] * np.clip(s[..., 0] / (234.0 - 25.0), 0, 1.1)[..., None]
    else:
        score = _warp(score, 1.0, 0, GROUP_DX, 0)
        streak = _warp(streak, 1.0, 0, GROUP_DX, 0)
    star = ndimage.binary_fill_holes(star_layer(m, 1137.0, 264.0))
    gold = (m[..., 0] > 150) & (m[..., 1] > 120) & (m[..., 2] < 90)
    core = ndimage.binary_fill_holes(gold & star)          # the star's outline and inside sit over the digits
    return np.clip(m + (score + streak) * ~core[..., None], 0, 255)


def sheet_3(run, wd):
    out = []
    zb = lambda a: zoom(a[22:76, 126:394], 4)
    for wname, t, which, lab in (('band_120.png', 180, 'exc', 'EXCELLENT'), ('band_149.png', 175, 'x8', 'x8'),
                                 ('band_250.png', 190, '', 'x4')):
        w = wor(wd, wname)
        o = ours(run, t)
        rows = [(f'4.15 / 4.16 meter box 4x ({lab}): WoR {wname[5:-4]} s', zb(w)),
                (f'ours t{t}: left edge 141.3 (WoR 136.0), border (79,98,157)', zb(o)),
                ('MOCK: left rim at 136.0 (the red lamp longer), border WoR\'s (64,71,121)' +
                 {'exc': ', EXCELLENT 0.9 tall (18 rows, WoR\'s)', 'x8': ', the "x" grey-white', '': ''}[which],
                 zb(meter_box(o, which)))]
        out.append(label_rows(rows))
    zs = lambda a: zoom(a[220:322, 915:1215], 3)
    o = ours(run, 190)
    rows = [('4.17 / 4.18 score and streak 3x: WoR band 120 s', zs(wor(wd, 'band_120.png'))),
            ('WoR band 250 s (the notch in the top bar at ~1034 is WoR\'s too: no change there)',
             zs(wor(wd, 'band_250.png'))),
            ('ours t190 (2.14): digits 2 lower, pitch 17.7 (WoR 19), grey 223 (240); streak 3.7 lower, pitch 17.5 (18.5), '
             'orange (234,118,1)', zs(o)),
            ('2.15 as built (mock B, approved): the group 13 left, the star 0.9x', zs(mock_b(o))),
            ('MOCK on 2.15: score up 2, pitch 19 (x1.07: the 0.86 squeeze becomes 0.92), grey 240; streak up 3.7, pitch '
             '18.5, WoR orange', zs(mock_b(o, True)))]
    out.append(label_rows(rows))
    return stack(out)


# ------------------------------------------------------------------ 4. guitar highways
# 4.19: our star power halo spills 40-50 units outside the rails (G - R at 10 / 24 / 40 units: ~30-55 / 12-39 / 3-20);
# WoR's stays within ~6. Kept to 3 units, gone by 8. 4.20: WoR's surface is near-black (median 3-5, p90 13); ours is
# the GH5 highway's mesh (median 24-27, p90 46-50): the user's DE setting (PreferredGuitarist/Bassist/DrummerHighway=
# GH5_Highway in the GHWTDE.ini under tools\paths.py GAME_CONFIG; the DE also has WOR_Highway), not the mod's
HALO_KEEP, HALO_END = 3.0, 8.0
COS = float(np.cos(np.arctan(0.383)))


def rail_dist(h, w, y0):
    """signed distance (units, perpendicular) to the nearest guitar highway for rows y0..h: < 0 inside one"""
    from mock_wor_check_v1 import rails_ours, OURS_TOP
    ys, xs = np.mgrid[y0:h, 0:w].astype(float)
    yy = np.maximum(ys, OURS_TOP)
    dv = np.clip(OURS_TOP - ys, 0, None)
    best = np.full(ys.shape, np.inf)
    for i in range(3):
        l, r = rails_ours(i, yy)
        s = np.maximum(l - xs, xs - r) * COS
        s = np.where(s > 0, np.hypot(s, dv), np.where(dv > 0, dv, s))
        best = np.minimum(best, s)
    return best


def halo_cut(o, ref, y0=330):
    """4.19: the halo outside the rails faded out between 3 and 8 units. The side elements (lit in `ref`, a frame
    without star power) stay: the halo over them is estimated from their row neighbours"""
    h, w = o.shape[:2]
    d = np.clip(rail_dist(h, w, y0), 0, None)
    t = np.clip((d - HALO_KEEP) / (HALO_END - HALO_KEEP), 0, 1)
    cut = t * t * (3 - 2 * t)                                   # 0 -> 1: how much of the halo goes
    el = (ref[y0:].max(2) > 14) & (d > 3.5)
    el = ndimage.binary_dilation(el, iterations=2)
    haze = o[y0:].copy()
    xs = np.arange(w)
    for y in range(h - y0):
        m = el[y]
        if m.any() and (~m).sum() > 2:
            for c in range(3):
                haze[y, m, c] = np.interp(xs[m], xs[~m], haze[y, ~m, c])
    sm = ndimage.gaussian_filter(haze, (3, 3, 0))
    gone = sm * cut[..., None]
    out = o.copy()
    # off the elements: the halo is all there is (our venue is black); on them: dimmed by the halo's share, hue kept
    # (subtracting the teal outright tints grey rims red)
    share = np.clip(gone.mean(2) / np.maximum(o[y0:].mean(2), 1.0), 0, 0.85)
    out[y0:] = np.where(el[..., None], o[y0:] * (1 - share)[..., None], np.clip(o[y0:] - o[y0:] * cut[..., None], 0, 255))
    return out


def plain_surface(o):
    """4.20: the highway's dark, grey surface (the mesh) near-black, like WoR's; lines, gems, sustains (bright or
    coloured) as they are"""
    from mock_wor_check_v1 import OURS_TOP
    h, w = o.shape[:2]
    y0 = int(OURS_TOP)
    inner = rail_dist(h, w, y0) <= -4.0
    r = o[y0:]
    v = r.max(2)
    sat = v - r.min(2)
    k = 0.15 + 0.85 * np.clip((v - 60.0) / 30.0, 0, 1)           # the mesh peaks ~55: all of it x0.15
    k = np.where((sat > 30) | ~inner, 1.0, k)
    out = o.copy()
    out[y0:] = r * k[..., None]
    return out


def sheet_4(run, wd):
    out = []
    o = ours(run, 175)
    ref = ours(run, 160)
    m = halo_cut(o, ref)
    crop = lambda a: a[340:720]
    rows = [('4.19 WoR band 147.5 s: the middle highway in star power (cyan, WoR\'s default): the light stays on the rails '
             '(within ~6 units)', crop(wor(wd, 'band_147.5.png'))),
            ('ours t175 (all three in star power): a teal halo 40-50 units out from every rail', crop(o)),
            ('MOCK: the halo kept to 3 units off the rails, gone by 8 (the rails, notes and side elements as they are)',
             crop(m))]
    out.append(label_rows(rows))
    zh = lambda a: zoom(a[380:700, 330:640], 2)
    rows = [('4.19 2x, between the left and middle highways: ours t175 | MOCK', side(zh(o), zh(m)))]
    out.append(label_rows(rows))
    o = ours(run, 160)
    zs = lambda a: zoom(a[400:700, 400:880], 2)
    rows = [('4.20 surface 2x: WoR band 250 s: near-black (median 3-5)', zs(wor(wd, 'band_250.png'))),
            ('ours t160: the GH5 highway\'s mesh (median 24-27): the DE\'s highway setting (GH5_Highway), not the mod', zs(o)),
            ('MOCK (a sketch of WoR\'s look; the DE\'s own WOR_Highway setting would be the real thing): the mesh '
             'near-black', zs(plain_surface(o)))]
    out.append(label_rows(rows))
    return stack(out)


def stack(ims):
    W = max(i.width for i in ims)
    out = Image.new('RGB', (W, sum(i.height for i in ims)))
    y = 0
    for i in ims:
        out.paste(i, (0, y))
        y += i.height
    return out


def main(run, wd, out):
    os.makedirs(out, exist_ok=True)
    only = os.environ.get('MOCK_ONLY')
    for tag, fn in (('1_strip_fx', sheet_1), ('2_notes_fill_lyrics', sheet_2), ('3_meter_score_streak', sheet_3),
                    ('4_highways', sheet_4)):
        if only and not tag.startswith(only):
            continue
        p = os.path.join(out, f'mock_polish_v1_{tag}.png')
        fn(run, wd).save(p)
        print('wrote', p)


if __name__ == '__main__':
    main(*sys.argv[1:4])
