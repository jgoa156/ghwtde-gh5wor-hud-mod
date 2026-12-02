"""One picture per pending decision (docs/mocks/choices/Q01..Q15, 2026-12-02): the question on top, the WoR / ours / mock
panels cut from the polish sheets (docs/mocks/mock_polish_v1_*.png) with big labels (the sheets' own labels are 8 px)."""
big labels (the sheets' own labels are 8 px)."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

M = r'E:\Dev\ghwt\ghwt-wor-hud\docs\mocks'
PREV = r'E:\Dev\ghwt\ghwt-wor-hud\build\preview'
OUT = os.path.join(M, 'choices')
os.makedirs(OUT, exist_ok=True)
S1, S2, S3, S4 = (os.path.join(M, f) for f in ('mock_polish_v1_1_strip_fx.png', 'mock_polish_v1_2_notes_fill_lyrics.png',
                                                  'mock_polish_v1_3_meter_score_streak.png', 'mock_polish_v1_4_highways.png'))
FT = ImageFont.truetype(r'C:\Windows\Fonts\segoeuib.ttf', 30)
FL = ImageFont.truetype(r'C:\Windows\Fonts\segoeuib.ttf', 22)
FS = ImageFont.truetype(r'C:\Windows\Fonts\segoeui.ttf', 20)
BG, LAB = (24, 24, 24), {'WoR': (255, 210, 60), 'Ours': (150, 200, 255), 'Mock': (120, 230, 140), '2.15': (150, 200, 255)}
_img = {}


def sheet(p):
    if p not in _img:
        _img[p] = Image.open(p).convert('RGB')
    return _img[p]


def content(p, y0, y1):
    """The panel under the label bar at y0 (bar ~20 px), black right margin trimmed."""
    im = sheet(p)
    a = np.asarray(im).astype(int)
    top = y0
    while top < y1 and ((a[top, :300, 0] > 50) & (a[top, :300, 1] < 25)).mean() > 0.3:
        top += 1
    while top < y1 and a[top, :300].max() < 8:
        top += 1
    seg = a[top:y1]
    cols = np.nonzero(seg.max(axis=(0, 2)) > 12)[0]
    return im.crop((0, top, int(cols.max()) + 1, y1))


def columns(im, n):
    """Split a side-by-side panel at its red separators into n pieces."""
    a = np.asarray(im).astype(int)
    red = ((a[..., 0] > 60) & (a[..., 1] < 25) & (a[..., 2] < 25)).mean(0) > 0.8
    xs = np.nonzero(red)[0]
    cuts, prev = [], -10
    for x in xs:
        if x - prev > 3:
            cuts.append(x)
        prev = x
    cuts = cuts[:n - 1]
    ends = [c for c in cuts]
    starts = [0] + [int(xs[(xs >= c) & (xs < c + 12)].max()) + 1 for c in cuts]
    stops = ends + [im.width]
    return [im.crop((s, 0, e, im.height)) for s, e in zip(starts, stops)]


def tag(label):
    return next((c for k, c in LAB.items() if label.startswith(k)), (230, 230, 230))


def card(name, title, rows, width=1100, note=None):
    """rows: [(image, label)] stacked, or [([images], [labels])] side by side."""
    blocks = []
    for r in rows:
        if isinstance(r[0], list):
            ims, labs = r
            h = max(i.height for i in ims)
            w = sum(i.width for i in ims) + 10 * (len(ims) - 1)
            b = Image.new('RGB', (w, h + 34), BG)
            x = 0
            d = ImageDraw.Draw(b)
            for i, l in zip(ims, labs):
                d.text((x + 6, 4), l, font=FL, fill=tag(l))
                b.paste(i, (x, 34))
                x += i.width + 10
        else:
            i, l = r
            b = Image.new('RGB', (i.width, i.height + 34), BG)
            ImageDraw.Draw(b).text((6, 4), l, font=FL, fill=tag(l))
            b.paste(i, (0, 34))
        k = width / b.width if b.width > width else 1.0
        blocks.append(b.resize((round(b.width * k), round(b.height * k)), Image.LANCZOS) if k != 1.0 else b)
    lines = title.split('\n')
    tw = max([FT.getlength(ln) for ln in lines] + [FS.getlength(ln) for ln in (note or '').split('\n')])
    W = int(max(max(b.width for b in blocks), tw + 4))
    head = 16 + 40 * len(lines) + (30 * len(note.split('\n')) + 6 if note else 0)
    out = Image.new('RGB', (W + 24, head + sum(b.height + 12 for b in blocks) + 12), BG)
    d = ImageDraw.Draw(out)
    y = 12
    for ln in lines:
        d.text((12, y), ln, font=FT, fill=(255, 255, 255))
        y += 40
    if note:
        for ln in note.split('\n'):
            d.text((12, y), ln, font=FS, fill=(200, 200, 200))
            y += 30
        y += 6
    for b in blocks:
        out.paste(b, (12, y))
        y += b.height + 12
    p = os.path.join(OUT, name + '.png')
    out.save(p)
    print(p, out.size)


def three(p, y0, y1, labs=('WoR', 'Ours now', 'Mock')):
    return (columns(content(p, y0, y1), len(labs)), list(labs))


card('Q01_run', 'Q1  Run a 30 s 3g1v check of 2.15a?',
     [(Image.open(os.path.join(M, 'socket_fix_2.15a_game_px.png')).convert('RGB'),
       'Mock: 1-player reference | 2.15 ghost rim | 2.15a socket fitted (top 3g1v, bottom band)')],
     note='Offline render of the built textures at 1080p pixels. The run checks it in game, with 0.3 item 1\'s list.')

# vspk
tiles = []
for n in ('f', 'l', 'r'):
    t = Image.open(os.path.join(PREV, f'WoR_HUD_vspk_{n}.png')).convert('RGBA')
    k = 4
    big = t.resize((t.width * k, t.height * k), Image.NEAREST)
    chk = Image.new('RGB', (max(big.width, 230), big.height), BG)
    dd = ImageDraw.Draw(chk)
    for yy in range(0, big.height, 12):
        for xx in range(0, big.width, 12):
            if (xx // 12 + yy // 12) % 2:
                dd.rectangle((xx, yy, xx + 11, yy + 11), fill=(90, 90, 90))
    dd.rectangle((big.width, 0, chk.width, chk.height), fill=BG)
    chk.paste(big, (0, 0), big)
    tiles.append(chk)
card('Q02_vspk', 'Q2  Spoken-note textures: pad to powers of two,\n      or exempt them from the test?', [
    (tiles, [f'vspk_{n}  {w}x{h}' for n, (w, h) in zip('flr', ((16, 56), (40, 128), (40, 128)))])], width=700,
    note='The only failing offline test (24 / 25), shown 4x on a checkerboard.\n'
         'Pad: 16x56 -> 16x64 and 40x128 -> 64x128 with transparent texels,\n'
         'sprite sizes adjusted to keep the look.\n'
         'Exempt: leave them as they are and list them as allowed in the test.')

card('Q03_4.1', 'Q3  4.1 Vocal star power glow in WoR\'s saturated cyan?', [
    (content(S1, 0, 260), 'WoR 149 s (only the vocalist in star power): saturated cyan'),
    (content(S1, 260, 520), 'Ours now (2.12 mint, taken from frames where guitarists were in SP too)'),
    (content(S1, 520, 780), 'Mock: WoR cyan (43,255,250), the glow under the lyrics 1.24x')],
    note='Reverses the approved 2.12 aqua-white (you already said "saturated cyan"; this is the mock of it).')
card('Q04_4.3', 'Q4  4.3 Brighter now-line glow, pure green core?', [three(S1, 780, 1268)], width=760,
     note='Mock: glow x1.6 trailing, x2.3-2.8 leading, core x1.18, no white tint. 4x zoom.')
card('Q05_4.4-4.5', 'Q5  4.4 / 4.5 See-through strip under the top line, no grey glow, dimmer lines?', [
    (content(S1, 1268, 1400), 'WoR 250 s, bright venue: more venue shows just under the top line'),
    (content(S1, 1400, 1532), 'Ours now: flat 0.65 alpha, a grey glow under the top line'),
    (content(S1, 1532, 1664), 'Mock: transmission 0.64 -> 0.35 over 13 u, grey glow gone, both lines 0.83x')])
card('Q06_4.6', 'Q6  4.6 Phrase markers like WoR\'s (grey 57, no cap, hard start)?', [three(S1, 1664, 2176)], width=560,
     note='4x zoom. Ours: grey 46, a 2 u cap above the top line, soft fade-in.')
card('Q07_4.8', 'Q7  4.8 Thicker, crisper note outline in WoR yellow?', [three(S2, 0, 220)],
     note='Mock: the wall ~1 u thicker inward, a 255 core, less haze outside, (255,248,50).')
card('Q08_4.9', 'Q8  4.9 Sung fill glow that swells near the now line?', [three(S2, 220, 498)],
     note='Mock: FWHM 28 u over the last 55 u before the now line, easing to 14 by 100 u.')
card('Q09_4.10', 'Q9  4.10 Keep the yellow outline round a star power fill?', [three(S2, 498, 776)],
     note='WoR keeps the yellow outline with cyan inside; ours is a solid cyan block.')
card('Q10_4.12-4.13', 'Q10  4.12 / 4.13 WoR lyric colours (cream upcoming, deeper blue sung)?', [
    (content(S2, 776, 848), 'WoR: sung (93,80,216), upcoming warm cream (240,236,221)'),
    (content(S2, 848, 920), 'Ours now: sung (118,110,240), upcoming grey (233,233,233)'),
    (content(S2, 920, 992), 'Mock: WoR\'s two colours')])
card('Q11_4.14', 'Q11  4.14 Shade the lyric band (darker top, soft bottom edge)?', [
    (content(S2, 992, 1116), 'WoR 250 s: darker at its top, a soft bottom edge'),
    (content(S2, 1116, 1240), '2.15 as built (mock A, approved): flat 0.92, hard edges'),
    (content(S2, 1240, 1364), 'Mock: 0.89 for the top 3 u easing to 0.8, a 2 u soft bottom edge')],
    note='This would change mock A, which you approved and 2.15 built.')
card('Q12_4.15-4.16', 'Q12  4.15 / 4.16 Meter box 5.3 u wider on the left, WoR border, grey "x", EXCELLENT 0.9 tall?', [
    (content(S3, 0, 236), 'WoR 120 s'), (content(S3, 236, 472), 'Ours now: left edge 141.3 (WoR 136.0), border (79,98,157)'),
    (content(S3, 472, 708), 'Mock: left rim at 136.0, border (64,71,121), EXCELLENT 0.9 tall'),
    (content(S3, 708, 944), 'WoR 149 s'), (content(S3, 944, 1180), 'Ours now: the "x" of x8 green'),
    (content(S3, 1180, 1416), 'Mock: the "x" grey-white')], width=900)
card('Q13_4.17-4.18', 'Q13  4.17 / 4.18 Score and streak digits like WoR\'s (higher, wider pitch)?', [
    (content(S3, 2124, 2450), 'WoR 120 s'), (content(S3, 3102, 3428), '2.15 as built (mock B)'),
    (content(S3, 3428, 3754), 'Mock: score up 2, pitch 19, grey 240; streak up 3.7, pitch 18.5, WoR orange')], width=900,
    note='Partly undoes your 2026-10-26 "way too stretched" call: the score squeeze 0.86 becomes 0.92.')
card('Q14_4.19', 'Q14  4.19 Keep the star power halo within ~6 u of the rails?', [
    (content(S4, 0, 400), 'WoR 147.5 s: the middle highway in star power, the light stays on the rails'),
    (content(S4, 400, 800), 'Ours now: a teal halo 40-50 u out from every rail'),
    (content(S4, 800, 1200), 'Mock: the halo kept to 3 u off the rails, gone by 8'),
    three(S4, 1200, 1860, ('Ours now, 2x', 'Mock, 2x'))], width=1000)
card('Q15_4.20', 'Q15  4.20 Highway surface: your DE setting, not the mod', [
    (content(S4, 1860, 2480), 'WoR 250 s: near-black surface'),
    (content(S4, 2480, 3100), 'Ours now: the GH5_Highway mesh (Preferred*Highway in your INI)'),
    (content(S4, 3100, 3720), 'Mock: near-black (a sketch; the DE\'s own WOR_Highway would be the real thing)')], width=800,
    note='Set by PreferredGuitaristHighway / Bassist / Drummer = GH5_Highway. The DE also has WOR_Highway.')
