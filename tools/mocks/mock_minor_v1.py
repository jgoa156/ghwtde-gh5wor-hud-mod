"""Mock v1: the "minor artifacts" list (user 2026-11-10, after the full-song run band-20261110-191223, with WoR crops).

A  vocal panel: the xN box and the phrase (streak) box 0.9x about their own centres, the xN box's gloss darker
B  vocal star power strip, charged: the fill static (the uncharged look, WoR's colours), only a thin bolt crackling over it
C  band star power tube, charged: the lightning with twice the junctions (WoR's bolt tiled every 27 rows, was 55), the
   glows at the fill's top and bottom end brighter and wider
D  vocal now line 0.8x as wide (NOW_W_SCALE 0.40 -> 0.32)
E  vocal now line in star power: one spinning star at a time (the DE's emitter: a new star every 0.05 s living 1 s, so
   ~3 visible shrinking copies) and no flying streaks (the DE's VH_SP_FX01 emitters; none in the WoR crop), the line in
   star power cyan (as now)
F  vocal notes: the rectangle 0.8x as tall, the end walls thinner than the top and bottom walls, softer, the ends 1.5
   units in (wider gaps between notes); a sung note's fill soft-edged over its walls (WoR's sung notes look blurred)

"now" = crops of run band-20261110-191223 (2560x1080, 1.5 px a canvas unit in the band layout's highway, the vocal
panel ~1.4 px a unit); "proposed" = those crops edited, or our textures re-drawn with the proposed values;
"WoR" = the user's crops (argv[1]: the folder with 4.png panel, 6.png tube, 7.png SP star, 8.png notes).

usage: python tools/mock_minor_v1.py <folder of the user's WoR crops>
"""
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
HERE = _TOOLS
sys.path.insert(0, HERE)
import paths          # noqa: E402
import wor_1g         # noqa: E402
import wor_art        # noqa: E402
import wor_vocals as V  # noqa: E402

REF = sys.argv[1]
RUN = os.path.join(HERE, '..', 'tests', 'results', 'band-20261110-191223')
PREV = os.path.join(HERE, '..', 'build', 'preview')
OUT = os.path.join(HERE, '..', 'docs', 'mocks', 'mock_minor_v1.png')
PX = 1.5                               # px per canvas unit on the vocal highway (band layout frames)


def frame(t):
    return Image.open(os.path.join(RUN, f'3g1v_{t}.png')).convert('RGB')


def font(n):
    for f in ('arialbd.ttf', 'arial.ttf'):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            pass
    return ImageFont.load_default()


def zoom(im, k):
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)


def fit_h(im, h):
    return im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)


# ---------------------------------------------------------------- A + B: the vocal panel and its strip
PANEL = (520, 30, 905, 104)           # frame px
XN = (681, 47, 738, 81)               # the xN box (frame px, measured)
PHRASE = (748, 45, 885, 83)           # the phrase box
STRIP = (535, 88, 894, 99)            # the star power strip's fill rows (y 89..98)
SEG_DIV = (712, 716)                  # the black gap between segments 1 and 2


def shrink_box(im, box, k, gloss_k=None):
    """the box's pixels k x about its centre, the vacated rim the panel's dark; gloss_k: the top half's brightness above
    the box's own mid tone scaled by gloss_k (a darker gloss)"""
    x0, y0, x1, y1 = box
    a = np.asarray(im.crop(box)).astype(float)
    if gloss_k is not None:
        h = a.shape[0]
        base = np.median(a[h // 2:], axis=(0, 1))
        for y in range(h // 2):
            w = 1.0 - y / (h / 2)
            a[y] = base + (a[y] - base) * (1.0 - (1.0 - gloss_k) * w)
    sub = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    bg = np.asarray(im.crop((x0, y0 - 2, x1, y0))).astype(float).mean(axis=(0, 1))
    out = im.copy()
    ImageDraw.Draw(out).rectangle((x0, y0, x1 - 1, y1 - 1), fill=tuple(int(v) for v in bg))
    w, h = round((x1 - x0) * k), round((y1 - y0) * k)
    out.paste(sub.resize((w, h), Image.LANCZOS), (x0 + (x1 - x0 - w) // 2, y0 + (y1 - y0 - h) // 2))
    return out


def strip_bolt(w, h, seed, amp=1.2, ky=1.4):
    """a thin bolt along the strip (px), white core in a soft cyan glow, no wide halo"""
    rnd = random.Random(seed)
    S = 4
    pts, x = [], 0.0
    while x < w:
        pts.append((x * S, (h / 2 - 1.0 + rnd.uniform(-amp, amp) * ky) * S))
        x += rnd.uniform(2.0, 4.5) * ky
    pts.append((w * S, (h / 2 - 1.0) * S))

    def layer(width, blur, rgb, g):
        m = Image.new('L', (w * S, h * S), 0)
        ImageDraw.Draw(m).line(pts, fill=255, width=max(1, round(width * S)))
        m = m.filter(ImageFilter.GaussianBlur(blur * S)).point(lambda v: min(255, int(v * g)))
        return Image.merge('RGBA', [Image.new('L', m.size, c) for c in rgb] + [m])
    out = layer(1.6, 0.9, (150, 240, 255), 0.9)
    out.alpha_composite(layer(0.8, 0.25, (245, 255, 255), 2.0))
    return out.resize((w, h), Image.LANCZOS)


def static_strip(im, level_x):
    """the uncharged fill's own rows (t140, same strip) laid along the charged strip up to level_x, then the bolt"""
    ref = frame('t140')
    col = ref.crop((600, STRIP[1], 601, STRIP[3]))
    out = im.copy()
    fill = col.resize((level_x - STRIP[0], STRIP[3] - STRIP[1]))
    out.paste(fill, (STRIP[0], STRIP[1]))
    # the gap between the two segments stays dark
    out.paste(im.crop((SEG_DIV[0], STRIP[1], SEG_DIV[1], STRIP[3])), (SEG_DIV[0], STRIP[1]))
    o = out.convert('RGBA')
    for i, (a, b) in enumerate(((STRIP[0], SEG_DIV[0]), (SEG_DIV[1], level_x))):
        o.alpha_composite(strip_bolt(b - a, STRIP[3] - STRIP[1], 40 + i), (a, STRIP[1]))
    return o.convert('RGB')


def row_panel():
    now = frame('t100')
    p = shrink_box(now, XN, 0.9, gloss_k=0.55)
    p = shrink_box(p, PHRASE, 0.9)
    p = static_strip(p, 780)
    k = 3
    return [zoom(now.crop(PANEL), k), zoom(p.crop(PANEL), k), fit_h(Image.open(os.path.join(REF, '4.png')).convert('RGB'), round((PANEL[3] - PANEL[1]) * k))]


# ---------------------------------------------------------------- C: the band star power tube (texture level)
def tube_render(tile, glow_k):
    full = os.path.join(PREV, 'WoR_HUD_spfull.png')
    arc = dict(png=paths.wor('basic_gems_png', '0c30522c.png'), rows=wor_1g.SP_FILL_ROWS, center=wor_1g.TEX_CENTER,
               every=3, **dict(wor_1g.SP_ARC, tile=tile))
    fr = wor_art.plasma_frames(full, paths.wor('basic_gems_png', 'a1c363bd.png'),
                               paths.wor('ui_shared_png2', 'noise_32x32x32.png'), 1, **wor_1g.SP_PLASMA_COLOURS,
                               core_k=wor_1g.SP_PLASMA_CORE_K, arc=arc)[0]
    base = Image.open(os.path.join(PREV, 'WoR_HUD_sp_base.png')).convert('RGBA')
    im = Image.new('RGBA', base.size, (14, 16, 20, 255))
    im.alpha_composite(base)
    im.alpha_composite(fr.resize(base.size, Image.LANCZOS))
    # the end glows (the plugin's cap sprites at the fill top and the bottom neon): a soft cyan blob at each end of
    # the fill, glow_k x as bright and 1 + (glow_k - 1) / 2 x as wide
    a = np.asarray(fr.resize(base.size).split()[3]) > 128
    rows = np.where(a.any(1))[0]
    for y in (rows[0] + 2, rows[-1] - 2):
        xs = np.where(a[y])[0]
        cx = (xs[0] + xs[-1]) / 2
        r = (xs[-1] - xs[0]) * 0.75 * (1 + (glow_k - 1) / 2)
        g = Image.new('L', base.size, 0)
        ImageDraw.Draw(g).ellipse((cx - r, y - r * 0.5, cx + r, y + r * 0.5), fill=255)
        g = g.filter(ImageFilter.GaussianBlur(r * 0.4)).point(lambda v: min(255, int(v * 1.1 * glow_k)))
        im.alpha_composite(Image.merge('RGBA', [Image.new('L', base.size, c) for c in (60, 255, 235)] + [g]))
    return im.convert('RGB')


def row_tube():
    now, new = tube_render(wor_1g.SP_ARC['tile'], 1.0), tube_render(round(wor_1g.SP_ARC['tile'] / 2), 1.7)
    h = 560
    return [fit_h(now, h), fit_h(new, h), fit_h(Image.open(os.path.join(REF, '6.png')).convert('RGB'), h)]


# ---------------------------------------------------------------- D + E: the now line, and in star power
LINE_X = 929                       # frame px
LINE_BOX = (LINE_X - 60, 80, LINE_X + 60, 232)


def thinner(im, k):
    """the now line's columns k x as wide about its centre (the background to its sides kept)"""
    out = im.copy()
    w = 14
    band = im.crop((LINE_X - w, LINE_BOX[1], LINE_X + w, LINE_BOX[3]))
    bg = im.crop((LINE_X - w - 2 * w, LINE_BOX[1], LINE_X - w, LINE_BOX[3]))
    out.paste(bg, (LINE_X - w, LINE_BOX[1]))
    nw = round(2 * w * k)
    sq = band.resize((nw, band.height), Image.LANCZOS)
    a = np.asarray(sq).astype(float)
    b = np.asarray(out.crop((LINE_X - nw // 2, LINE_BOX[1], LINE_X - nw // 2 + nw, LINE_BOX[3]))).astype(float)
    out.paste(Image.fromarray(np.maximum(a, b).astype(np.uint8)), (LINE_X - nw // 2, LINE_BOX[1]))
    return out


def sp_single(t):
    """the star power line with one star: the comet area cleared to the highway's dark, the cyan bolt redrawn thinner,
    one Star03 stroke star (the particle's colour, additive) at the comet's spot"""
    im = frame(t)
    o = im.copy()
    clean = Image.new('RGB', (LINE_BOX[2] - LINE_BOX[0], LINE_BOX[3] - 112), (6, 10, 14))
    o.paste(clean, (LINE_BOX[0], 112))
    bolt = Image.open(os.path.join(PREV, 'WoR_HUD_vnow_c0.png')).convert('RGBA')
    bh = round(V.NOW_BOX[3] * PX)
    bw = round(V.NOW_BOX[2] * PX * 0.32)
    bolt = bolt.resize((bw, bh), Image.LANCZOS)
    oo = o.convert('RGBA')
    top = round(118 - (V.NOW_BOX[3] * PX - (232 - 118)) / 2) - 4
    oo.alpha_composite(bolt, (LINE_X - bw // 2, top))
    star = V._star()
    s = 44                                   # one star at the size of the biggest copy now (start scale STAR_SCALE)
    star = star.resize((s, s), Image.LANCZOS)
    a = np.asarray(star.split()[3]).astype(float) / 255.0
    a = np.clip(a * 1.6 + np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))) / 255.0 * 0.8, 0, 1)
    base = np.asarray(oo.crop((LINE_X - s // 2, 170 - s // 2, LINE_X - s // 2 + s, 170 - s // 2 + s))).astype(float)
    col = np.array([150, 255, 255, 0.0])
    base[..., :3] = np.minimum(255, base[..., :3] + a[..., None] * col[:3])
    oo.paste(Image.fromarray(base.astype(np.uint8)), (LINE_X - s // 2, 170 - s // 2))
    # the area above the comet keeps the frame (the top line and its arrow)
    oo.paste(im.crop((LINE_BOX[0], LINE_BOX[1], LINE_BOX[2], 112)), (LINE_BOX[0], LINE_BOX[1]))
    return oo.convert('RGB')


def row_lines():
    k = 2.2
    a, b = frame('t130'), frame('t110')
    tiles = [zoom(a.crop(LINE_BOX), k), zoom(thinner(a, 0.8).crop(LINE_BOX), k),
             zoom(b.crop(LINE_BOX), k), zoom(sp_single('t110').crop(LINE_BOX), k)]
    h = tiles[0].height
    return tiles, fit_h(Image.open(os.path.join(REF, '7.png')).convert('RGB'), h)


# ---------------------------------------------------------------- F: notes
def note_img(length, h_k=1.0, edge_y=V.NOTE_EDGE, edge_x=V.NOTE_EDGE, blur=1.0, inset=0.0, sung=0.0, soft_fill=False,
             px=PX * 2):
    """one note drawn directly at px per canvas unit (what the stretched band texture shows on screen)"""
    S = 4
    sp_h = V.NOTE_H_CANVAS * 32 / 17
    W, H = round((length + 8) * px), round((sp_h + 6) * px)
    cy = H / 2
    hh = V.NOTE_H_CANVAS * h_k / 2
    x0, x1 = 4 * px + inset * px, (4 + length) * px - inset * px
    y0, y1 = cy - hh * px, cy + hh * px
    big = (W * S, H * S)

    def rect(ex, ey, grow=0.0):
        m = Image.new('L', big, 0)
        d = ImageDraw.Draw(m)
        X0, Y0, X1, Y1 = (x0 - grow * px) * S, (y0 - grow * px) * S, (x1 + grow * px) * S, (y1 + grow * px) * S
        exs, eys = ex * px * S, ey * px * S
        d.rectangle((X0, Y0, X1, Y0 + eys), fill=255)
        d.rectangle((X0, Y1 - eys, X1, Y1), fill=255)
        d.rectangle((X0, Y0, X0 + exs, Y1), fill=255)
        d.rectangle((X1 - exs, Y0, X1, Y1), fill=255)
        return m
    k = px * S
    glow = rect(edge_x + 2, edge_y + 1).filter(ImageFilter.GaussianBlur(2.8 * blur * k / 1.88))
    out = Image.new('RGBA', big, (0, 0, 0, 255))
    out.alpha_composite(Image.merge('RGBA', [Image.new('L', big, c) for c in V.NOTE_GLOW] + [glow.point(lambda v: min(255, int(v * 1.35)))]))
    wall = rect(edge_x, edge_y)
    if blur > 1.0:
        wall = wall.filter(ImageFilter.GaussianBlur(0.45 * (blur - 1.0) * 4 * k / 4))
    out.alpha_composite(Image.merge('RGBA', [Image.new('L', big, c) for c in V.NOTE_RGB] + [wall]))
    core = rect(max(0.3, edge_x / 3), max(0.3, edge_y / 3))
    if blur > 1.0:
        core = core.filter(ImageFilter.GaussianBlur(0.6 * k / 4))
    out.alpha_composite(Image.merge('RGBA', [Image.new('L', big, c) for c in V.NOTE_CORE] + [core.point(lambda v: v // 2)]))
    if sung > 0:
        f = Image.new('L', big, 0)
        fx1 = x0 + (x1 - x0) * sung
        if soft_fill:      # over the walls, its edges soft (blur 1.2 units)
            ImageDraw.Draw(f).rectangle((x0 * S, y0 * S, fx1 * S, y1 * S), fill=255)
            f = f.filter(ImageFilter.GaussianBlur(1.2 * k))
        else:              # the inside + FILL_OVERLAP into the walls, hard
            o = V.FILL_OVERLAP
            ImageDraw.Draw(f).rectangle(((x0 + (edge_x - o) * px) * S, (y0 + (edge_y - o) * px) * S, fx1 * S,
                                         (y1 - (edge_y - o) * px) * S), fill=255)
        out.alpha_composite(Image.merge('RGBA', [Image.new('L', big, c) for c in V.NOTE_RGB] + [f]))
    return out.resize((W, H), Image.LANCZOS).convert('RGB')


def note_row(now):
    """a sung note, then upcoming ones with the song's tight gaps (DE sprites end to end, 8 units apart)"""
    kw = {} if now else dict(h_k=0.8, edge_y=2.6, edge_x=1.8, blur=1.35, inset=1.5)
    lens, gap = [70, 16, 34, 52, 22, 40], 8.0
    ims = []
    for i, L in enumerate(lens):
        ims.append(note_img(L, sung=1.0 if i == 0 else 0.0, soft_fill=not now, **kw))
    pxu = PX * 2
    W = round((sum(lens) + gap * (len(lens) - 1) + 8) * pxu)
    H = ims[0].height
    out = Image.new('RGB', (W, H), (0, 0, 0))
    x = 0.0
    for L, im in zip(lens, ims):
        a = np.asarray(out.crop((round(x * pxu), 0, round(x * pxu) + im.width, H))).astype(int)
        b = np.asarray(im).astype(int)
        w = min(a.shape[1], b.shape[1])
        a[:, :w] = np.maximum(a[:, :w], b[:, :w])
        out.paste(Image.fromarray(a.astype(np.uint8)), (round(x * pxu), 0))
        x += L + gap
    return out


def row_notes():
    now, new = note_row(True), note_row(False)
    ref = Image.open(os.path.join(REF, '8.png')).convert('RGB').crop((100, 30, 760, 90))
    # the WoR crop: 116.5 px between the lines = 102 canvas units: brought to our 3 px a unit
    k = (PX * 2) / (116.5 / 102)
    return [now, new, zoom(ref, k)]


# ---------------------------------------------------------------- sheet
def label(im, text, size=18):
    im = im.copy()
    d = ImageDraw.Draw(im)
    f = font(size)
    w = d.textlength(text, font=f)
    d.rectangle((0, 0, w + 10, size + 8), fill=(0, 0, 0))
    d.text((5, 3), text, fill=(255, 255, 0), font=f)
    return im


def hstack(ims, gap=10, bg=(40, 40, 40)):
    h = max(i.height for i in ims)
    out = Image.new('RGB', (sum(i.width for i in ims) + gap * (len(ims) - 1), h), bg)
    x = 0
    for i in ims:
        out.paste(i, (x, 0))
        x += i.width + gap
    return out


def main():
    rows = []
    a = row_panel()
    rows.append(('A + B  vocal panel: xN box and phrase box 0.9x, xN gloss darker; strip charged: static fill, thin bolt',
                 hstack([label(a[0], 'NOW t100'), label(a[1], 'PROPOSED'), label(a[2], 'WoR')])))
    c = row_tube()
    rows.append(('C  band SP tube, charged (textures): 2x lightning junctions, top + bottom glows 1.7x',
                 hstack([label(c[0], 'NOW'), label(c[1], 'PROPOSED'), label(c[2], 'WoR')])))
    t, ref7 = row_lines()
    rows.append(('D  now line 0.8x as wide      E  star power: ONE star (no shrinking copies), no flying blue streaks (WoR shows none), the line SP cyan',
                 hstack([label(t[0], 'D NOW t130'), label(t[1], 'D PROPOSED'), label(t[2], 'E NOW t110'),
                         label(t[3], 'E PROPOSED'), label(ref7, 'WoR')])))
    n = row_notes()
    rows.append(('F  notes: 0.8x tall, end walls thinner than top/bottom, softer, ends 1.5 units in; sung fill soft '
                 '(3 px a unit)', None))
    W = max(r[1].width for r in rows if r[1] is not None)
    notes = Image.new('RGB', (W, n[0].height * 2 + n[2].height + 20), (40, 40, 40))
    notes.paste(label(n[0], 'NOW (sung, then upcoming)', 16), (0, 0))
    notes.paste(label(n[1], 'PROPOSED', 16), (0, n[0].height + 10))
    notes.paste(label(n[2], 'WoR (same scale)', 16), (0, 2 * n[0].height + 20))
    rows[-1] = (rows[-1][0], notes)
    W = max(r[1].width for r in rows)
    head = 60
    H = head + sum(r[1].height + 44 for r in rows)
    sheet = Image.new('RGB', (W + 20, H), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), 'mock_minor_v1: the minor artifacts (run band-20261110-191223 vs the WoR crops)', fill=(255, 255, 255), font=font(24))
    d.text((10, 38), 'NOW = run crops / shipped textures; PROPOSED = those edited or re-drawn with the proposed values',
           fill=(200, 200, 200), font=font(16))
    y = head
    for title, im in rows:
        d.text((10, y + 8), title, fill=(255, 255, 255), font=font(19))
        sheet.paste(im, (10, y + 36))
        y += im.height + 44
    sheet.save(OUT)
    print(os.path.abspath(OUT), sheet.size)


if __name__ == '__main__':
    main()
