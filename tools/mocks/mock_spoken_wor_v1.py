"""Mock v1 of WoR-style spoken notes (user 2026-11-10: "Mock spoken notes"), drawn on the full-song band run
band-20261110-063120 (2560x1080, 1.5 px per canvas unit; vocal highway top line y 94, bottom line y 247).
The song's last words "Thank you ve-ry much" are spoken: t178 (coming, right of the now line), t180 (passed).

WoR (reference video WOR_microphone_gameplay.mp4, 720p = 1 px per unit; scripts vocals_highway):
  - no bar in the highway: the bottom outline itself rises into a flat-topped bump over the spoken note
    (vocal_highway_note_spoken01 = the raised top, _cap = the slanted ends), the whole outline profile (bright line +
    thin second line) lifted, ~11 units high, caps ~6 units wide (slope ~62 deg), the line under it cut away
    (vocals_spoken_word_mask_bar, multiply);
  - every spoken word is its own full WoR trapezoid (user 2026-11-10: "spaced trapezoids for each word just like
    WOR"): flat top 32 units (or the word's length when longer) from the word's start, caps 4.5 units outside, at
    least g_vocal_spoken_min_gap_px (8 units) of base line between bumps (a bump that would overlap is pushed right);
  - sung: a yellow bar (paint, 2 units under the note: g_vocal_spoken_paint_pos_offset_y 85.5 vs 83.5) at the
    base inside the bump, as long as the sung part; cyan in star power; missed: the bump stays empty.

Out: docs/mocks/mock_spoken_wor_v1.png
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

import sys
_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
ROOT = os.path.dirname(_TOOLS)
RUN = os.path.join(ROOT, 'tests', 'results', 'band-20261110-063120')
WOR_ZOOM = os.path.join(ROOT, 'docs', 'mocks', 'wor_spoken_ref.png')   # WoR video crops, 6x
OUT = os.path.join(ROOT, 'docs', 'mocks', 'mock_spoken_wor_v1.png')

U = 1.5
BOT_Y = 247
NOW_X = 930
HW = (320, 40, 2240, 330)
H = 11 * U          # bump height
CAP = 4.5 * U       # cap width (WoR f0240: base 41 units, top 32)
TOP_MIN = 32 * U    # WoR's flat top (every spoken word in the video: ~32 units)
MIN_GAP = 8 * U     # g_vocal_spoken_min_gap_px
SS = 4              # supersampling


def frame(t):
    return Image.open(os.path.join(RUN, f'3g1v_{t}.png')).convert('RGB')


def red_notes(im):
    """the DE's spoken bars (red, cyan edges): x runs on row 172"""
    a = np.asarray(im).astype(int)
    row = a[172]
    red = (row[:, 0] > row[:, 1] + 70) & (row[:, 0] > row[:, 2] + 70)
    xs = np.nonzero(red)[0]
    runs, s, p = [], xs[0], xs[0]
    for x in xs[1:]:
        if x != p + 1:
            runs.append((s, p + 1))
            s = x
        p = x
    runs.append((s, p + 1))
    return runs


def bumps(notes):
    """one WoR trapezoid per word: flat top from the word's start, at least TOP_MIN wide (the word's length when
    longer), caps outside it; a bump that would come closer than MIN_GAP to the previous one is pushed right"""
    out = []
    for x0, x1 in notes:
        b0 = x0 - CAP
        if out and b0 < out[-1][1] + MIN_GAP:
            b0 = out[-1][1] + MIN_GAP
        out.append((b0, b0 + 2 * CAP + max(x1 - x0, TOP_MIN)))
    return out


def erase_bars(m, notes):
    d = ImageDraw.Draw(m)
    for x0, x1 in notes:
        d.rectangle((x0 - 2, 158, x1 + 2, 190), fill=(0, 0, 0))


def raise_line(m, groups):
    """lift the bottom outline's profile over each bump (base extents) (column shift, supersampled)"""
    a = np.asarray(m).astype(float)
    y0, y1 = BOT_Y - 6, BOT_Y + 11                 # the outline's rows (bright 247, thin second line 252/253)
    prof = a[y0:y1, 1200].copy()                   # a clean column (the line is the same all along)
    top = int(BOT_Y - H - 8)
    for bx0, bx1 in groups:
        X0, X1 = int(bx0) - 2, int(bx1) + 3
        a[top:y1, X0:X1] = 0                        # the line under the bump cut (WoR's mask)
        rows = np.arange(top * SS, y1 * SS) / SS + 0.5 / SS
        cols = np.arange(X0 * SS, X1 * SS) / SS + 0.5 / SS
        off = np.clip(np.minimum(cols - bx0, bx1 - cols) / CAP, 0, 1) * H
        src = rows[:, None] + off[None, :] - y0     # source row in the profile
        i = np.clip(np.floor(src).astype(int), 0, len(prof) - 2)
        f = np.clip(src - i, 0, 1)[..., None]
        val = prof[i] * (1 - f) + prof[i + 1] * f
        val[(src < 0) | (src > len(prof) - 1)] = 0
        val = val.reshape(y1 - top, SS, X1 - X0, SS, 3).mean(axis=(1, 3))
        a[top:y1, X0:X1] = np.maximum(a[top:y1, X0:X1], val)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def fill(m, bs, colour, upto=None):
    """the sung paint: a bar at the base under the bump's flat top, up to x `upto`"""
    layer = Image.new('RGB', m.size)
    d = ImageDraw.Draw(layer)
    core = Image.new('RGB', m.size)
    dc = ImageDraw.Draw(core)
    for b0, b1 in bs:
        x0, x1 = b0 + CAP + 2 * U, b1 - CAP - 2 * U
        x1 = min(x1, upto) if upto else x1
        if x1 <= x0:
            continue
        d.rounded_rectangle((x0 + 1, BOT_Y - 2.5 * U, x1 - 1, BOT_Y + 3 * U), radius=3, fill=colour)
        dc.line([(x0 + 3, BOT_Y), (x1 - 3, BOT_Y)], fill=tuple(min(255, v // 2 + 140) for v in colour), width=2)
    glow = layer.filter(ImageFilter.GaussianBlur(4)).point(lambda v: v * 0.6)
    m = ImageChops.add(m, glow)
    m = ImageChops.lighter(m, layer)
    return ImageChops.lighter(m, core)


def label(img, text, size=24):
    d = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype('arialbd.ttf', size)
    except OSError:
        f = ImageFont.load_default()
    d.rectangle((0, 0, d.textlength(text, font=f) + 16, size + 10), fill=(20, 20, 20))
    d.text((8, 4), text, fill=(255, 220, 90), font=f)
    return img


def mock(t, colour=None):
    o = frame(t)
    notes = red_notes(o)
    m = o.copy()
    erase_bars(m, notes)
    bs = bumps(notes)
    m = raise_line(m, bs)
    if colour:
        m = fill(m, bs, colour)
    return o, m, notes


def zoom(im, notes, k=4):
    bs = bumps(notes)
    x0, x1 = int(bs[0][0] - 20), int(bs[-1][1] + 20)
    return im.crop((x0, 218, x1, 262)).resize(((x1 - x0) * k, 44 * k), Image.LANCZOS)


def main():
    W = 1920
    rows = []
    o178, m178, _ = mock('t178')
    rows += [label(o178.crop(HW), 'ours t178: spoken notes = red bars mid-highway'),
             label(m178.crop(HW), 'mock t178: one full-size WoR trapezoid per word, 8 units of line between them, line cut under each')]
    o180, m180, n180 = mock('t180')
    _, y180, _ = mock('t180', (255, 226, 20))
    _, c180, _ = mock('t180', (40, 220, 255))
    rows += [label(o180.crop(HW), 'ours t180: passed'),
             label(m180.crop(HW), 'mock t180: passed, not sung (the capture has no mic): the bumps stay empty')]
    # zoomed: missed / sung / sung in star power
    zs = [zoom(m178, red_notes(o178)), zoom(m180, n180), zoom(y180, n180), zoom(c180, n180)]
    names = ['coming (t178)', 'missed', 'sung', 'sung, star power']
    zw, zh = zs[0].width, zs[0].height
    zrow = Image.new('RGB', (2 * zw + 10, 2 * zh + 10), (255, 0, 255))
    for i, (z, n) in enumerate(zip(zs, names)):
        zrow.paste(label(z, n, 22), ((i % 2) * (zw + 10), (i // 2) * (zh + 10)))
    rows.append(zrow)
    if os.path.exists(WOR_ZOOM):
        rows.append(label(Image.open(WOR_ZOOM).convert('RGB'), 'WoR reference (720p, 6x): unsung, sung (partly, then whole), sung in star power', 20))
    hsum = 0
    fitted = []
    for r in rows:
        if r.width != W:
            r = r.resize((W, int(r.height * W / r.width)), Image.LANCZOS)
        fitted.append(r)
        hsum += r.height + 10
    sheet = Image.new('RGB', (W, hsum), (255, 0, 255))
    y = 0
    for r in fitted:
        sheet.paste(r, (0, y))
        y += r.height + 10
    sheet.save(OUT)
    print(OUT, sheet.size)


if __name__ == '__main__':
    main()
