"""Mock: the now line's colours calibrated against the game itself (user 2026-11-10 after the 2.08 run: "Yes, mock it").

2.08 in game (run band-20261110-232741), the line's brightest column at WoR's scale (crop 869..989 x 120..225 of the
2560x1080 frame, downscaled to 1 px a unit, mean over the rows, median over the frames): green 105,189,40, SP 81,252,251;
2.07 (run band-20261110-223324): green 109,222,77, SP 119,232,248. WoR (720p video, same measure): green 84,168,13 (m060),
SP 26,208,219 (m045). mock_vocal_cal_v1 rendered the line with PIL's antialiasing resize, which averages the 64-texel
bolt over its whole footprint; the game samples it far sharper, so its cores came out ~15-40 brighter than the mock said.

Those numbers were also polluted: notes, fills and the 2.08 trail cross the line, and WoR's highway is see-through
(the venue video behind it, cutscene frames). CLEAN measure (tools/line_measure.py idea): rows with nothing crossing
within 6..30 units of the line; WoR frames only where the background 38..45 units away is plain (std < 14), the excess
over that background; profile across the line at 1 px a unit by distance (both sides averaged):
  WoR green (23 frames on black):  0:33,143,25 1:16,117,3 2:11,94,2 4:8,69,0 6:8,51,0 8:4,39,0 12:1,21,0 16:0,11,0 20:0,3,0
                                   -> WoR's GREEN line glows ~20 units each side, not only in star power
  2.08 green:                      0:90,184,34 1:33,102,9 2:9,37,2 3:2,7,0 4+: 0  -> a bright, whitish hairline only
  WoR SP (m073, the one clean SP frame; over WoR's SP background 0,0,41):
                                   0:30,188,169 1:25,178,162 2:24,146,138 4:14,106,104 6:16,93,93 8:14,80,80 12:3,44,47
  2.08 SP:                         0:45,250,250 1:6,236,247 2:1,173,189 4:0,114,125 6:0,95,104 -> halo right, core too bright
Here the line is rendered as the game draws it ('point': bilinear at each pixel, no mipmaps; 'mip'), each model checked
against BOTH runs (clean measure), and: a GREEN halo sprite (WoR's green excess over its background, alpha by distance)
shown out of star power, the SP halo kept, and both cores (core + glow colours) solved so the peak hits WoR's.

usage: python tools/mock_line_cal_v1.py <2.08 run folder> <scratchpad with wor_mic/>
"""
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import wor_vocals as wv  # noqa: E402

RUN, REF = sys.argv[1], sys.argv[2]
OUT = os.path.join(_TOOLS, '..', 'docs', 'mocks', 'mock_line_cal_v1.png')
U = 1.5
SEEDS = range(11, 11 + wv.NOW_FRAMES)
MEAS = dict(g207=(91, 220, 70), sp207=(103, 232, 250), g208=(90, 183, 34), sp208=(45, 250, 250))   # clean measure
WOR = dict(g=(33, 143, 25), sp=(30, 188, 170))                                   # clean, the peak over the background
# WoR's green line glow: its excess over the background by distance (units), G / 255 as alpha beyond the core (the
# core's own glow covers 0..1), rgb by the excess's ratio at 1-2 units (R .12, B ~0 of G)
G_HALO = dict(rgb=(30, 255, 5), width=48.0, prof=((0, 0.40), (1, 0.40), (2, 0.35), (3, 0.30), (4, 0.265), (6, 0.20),
                                                 (8, 0.153), (10, 0.114), (12, 0.082), (16, 0.043), (20, 0.012),
                                                 (24, 0.0)))
# the SP halo refitted to m073's excess (2.08's, fitted on frames with a background behind the line, ran ~15-20 too
# strong past 12 units): G / 205 beyond the core, rgb by the excess's ratio at 4-10 units (R .15, B 1.0 of G)
SP_HALO2 = dict(rgb=(30, 205, 205), width=64.0, prof=((0, 0.62), (2, 0.60), (4, 0.50), (6, 0.44), (8, 0.38), (10, 0.30),
                                                      (12, 0.21), (16, 0.125), (20, 0.06), (24, 0.024), (28, 0.01),
                                                      (32, 0.0)))
COL = {'2.07': dict(NOW_CORE=(190, 255, 150), NOW_GLOW=(20, 200, 20), NOW_SP_CORE=(210, 255, 255), NOW_SP_GLOW=(0, 190, 255)),
       '2.08': dict(NOW_CORE=(165, 225, 70), NOW_GLOW=(40, 160, 10), NOW_SP_CORE=(110, 235, 245), NOW_SP_GLOW=(0, 200, 215))}


def sample(t, w_px, h_px, x0, mode):
    """the texture (H x W x 4, 0..1) drawn over w_px x h_px screen pixels starting at sub-pixel x0: 'point' bilinear at
    each pixel centre (no mipmaps), 'mip' box-filtered to the footprint first (a mipmapped texture's level)"""
    H, W = t.shape[:2]
    if mode == 'mip':
        lvl = max(0, int(np.floor(np.log2(W / w_px))))
        tt = t
        for _ in range(lvl):
            tt = 0.25 * (tt[0::2, 0::2] + tt[1::2, 0::2] + tt[0::2, 1::2] + tt[1::2, 1::2])
        t, H, W = tt, tt.shape[0], tt.shape[1]
    out = np.zeros((h_px, int(np.ceil(x0 + w_px)) + 1, 4))
    ys = (np.arange(h_px) + 0.5) / h_px * H - 0.5
    for xi in range(out.shape[1]):
        u = ((xi + 0.5) - x0) / w_px
        if not 0 <= u <= 1:
            continue
        xs = u * W - 0.5
        xa = int(np.clip(np.floor(xs), 0, W - 1))
        xb, fx = min(W - 1, xa + 1), xs - np.floor(xs)
        ya = np.clip(np.floor(ys).astype(int), 0, H - 1)
        yb, fy = np.clip(ya + 1, 0, H - 1), (ys - np.floor(ys))[:, None]
        col = (t[ya, xa] * (1 - fx) + t[ya, xb] * fx) * (1 - fy) + (t[yb, xa] * (1 - fx) + t[yb, xb] * fx) * fy
        out[:, xi] = col
    return out


def halo_layer(n_px, centre, halo):
    xs = np.arange(n_px) + 0.5 - centre
    dd, aa = zip(*halo['prof'])
    g = np.interp(np.abs(xs) / U, dd, aa) * (np.abs(xs) < halo['width'] * U / 2)
    return g[:, None] * np.array(halo['rgb'], float)[None, :]


def game_render(core, glow, seed, mode, halo=None, frac=0.3):
    """the line over black at 1.5 px a unit (Add: rgb x alpha added), 120 x 105 px as the measure's crop (the line at
    x 60 + frac), rows from inside the sprite"""
    t = np.asarray(wv._lightning(core, glow, seed)).astype(float) / 255
    w_px, h_px = wv.NOW_BOX[2] * wv.NOW_W_SCALE * U, wv.NOW_BOX[3] * U
    cx = 60 + frac
    a = np.zeros((int(h_px), 120, 3))
    if halo:
        a += halo_layer(120, cx, halo)[None, :, :]
    s = sample(t, w_px, int(h_px), 0.0, mode)
    x0 = int(np.floor(cx - w_px / 2))
    s = sample(t, w_px, int(h_px), cx - w_px / 2 - x0, mode)
    n = min(s.shape[1], 120 - x0)
    a[:, x0:x0 + n] += s[:, :n, :3] * s[:, :n, 3:] * 255
    a = a.clip(0, 255)
    return a[20:125]


def measure(a):
    """the run measure: downscale to 1 px a unit (LANCZOS), the brightest column's mean over the rows"""
    im = Image.fromarray(a.astype(np.uint8)).resize((80, 70), Image.LANCZOS)
    b = np.asarray(im).astype(float)
    k = int(b.sum(2).mean(0).argmax())
    return b[:, k].mean(0)


def line_meas(core, glow, mode, halo=None):
    return np.median([measure(game_render(core, glow, s, mode, halo, f)) for s in SEEDS for f in (0.0, 0.33, 0.67)], 0)


def model_profile(core, glow, seed, mode, halo):
    """the model's line profile at 1 px a unit by distance 0..30 (both sides averaged), as tools/line_measure"""
    a = game_render(core, glow, seed, mode, halo, 0.3)
    b = np.asarray(Image.fromarray(a.astype(np.uint8)).resize((80, 70), Image.LANCZOS)).astype(float).mean(0)
    k = int(b.sum(1).argmax())
    n = min(k, len(b) - 1 - k, 30)
    out = np.zeros((31, 3))
    for d in range(n + 1):
        out[d] = (b[k - d] + b[k + d]) / 2
    return out


def solve(core, glow, target, mode, halo=None):
    """scale core and glow per channel (one factor each channel, both layers) until the measure hits target"""
    k = np.ones(3)
    for _ in range(14):
        m = line_meas(tuple(int(round(min(255, c * kk))) for c, kk in zip(core, k)),
                      tuple(int(round(min(255, c * kk))) for c, kk in zip(glow, k)), mode, halo)
        for ch in range(3):
            if m[ch] > 1:
                k[ch] *= (target[ch] / m[ch]) ** 0.8
        k = k.clip(0.0, 3.0)
    c = tuple(int(round(min(255, v * kk))) for v, kk in zip(core, k))
    g = tuple(int(round(min(255, v * kk))) for v, kk in zip(glow, k))
    return c, g, line_meas(c, g, mode, halo)


def run_crop(path):
    return Image.open(path).convert('RGB').crop((869, 100, 989, 245))


def main():
    halo = dict(rgb=wv.NOW_HALO_RGB, width=wv.NOW_HALO_W, prof=wv.NOW_HALO_PROF)
    best, best_err = None, 1e9
    for mode in ('point', 'mip'):
        err = []
        for ver in ('2.07', '2.08'):
            c = COL[ver]
            g = line_meas(c['NOW_CORE'], c['NOW_GLOW'], mode)
            sp = line_meas(c['NOW_SP_CORE'], c['NOW_SP_GLOW'], mode, halo if ver == '2.08' else None)
            mg, msp = MEAS['g' + ver.replace('.', '')], MEAS['sp' + ver.replace('.', '')]
            print(f'model {mode:5s} {ver}: green {g.astype(int)} (game {mg})  SP {sp.astype(int)} (game {msp})')
            err += list(np.abs(g - mg)) + list(np.abs(sp - msp))
        e = float(np.mean(err))
        print(f'model {mode}: mean |model - game| {e:.1f}')
        if e < best_err:
            best, best_err = mode, e
    print('using', best)
    c08 = COL['2.08']
    gc, gg, gm = solve(c08['NOW_CORE'], c08['NOW_GLOW'], WOR['g'], best, G_HALO)
    sc, sg, sm = solve(c08['NOW_SP_CORE'], c08['NOW_SP_GLOW'], WOR['sp'], best, SP_HALO2)
    print('PROPOSED NOW_CORE', gc, 'NOW_GLOW', gg, '+ green halo -> model', gm.astype(int), 'WoR', WOR['g'])
    print('PROPOSED NOW_SP_CORE', sc, 'NOW_SP_GLOW', sg, '-> model', sm.astype(int), 'WoR', WOR['sp'])
    for name, c, g, h in (('green', gc, gg, G_HALO), ('SP', sc, sg, SP_HALO2)):
        pr = np.median([model_profile(c, g, s, best, h) for s in SEEDS], 0)
        print('  proposed', name, 'profile', ' '.join(f'{d}:{int(pr[d][0])},{int(pr[d][1])},{int(pr[d][2])}' for d in (0, 1, 2, 4, 6, 8, 12, 16, 20, 24, 28)))
    # sheet: per colour, WoR crop | 2.08 game crop | 2.08 model | proposed model (all at 1.5 px a unit, 3x)
    def tile(a, text):
        im = Image.fromarray(a.astype(np.uint8))
        im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
        out = Image.new('RGB', (im.width, im.height + 40), (24, 24, 24))
        out.paste(im, (0, 40))
        ImageDraw.Draw(out).text((6, 4), text, fill=(255, 255, 90))
        return out

    def wor_crop(m):
        im = Image.open(os.path.join(REF, 'wor_mic', m + '.png')).convert('RGB')
        a = np.asarray(im).astype(float)[512:582, 299:499]
        k = int(np.median(a.sum(2), 0).argmax())
        im = Image.fromarray(a[:, max(0, k - 40):k + 40].astype(np.uint8))
        return np.asarray(im.resize((120, 105), Image.LANCZOS)).astype(float)   # to 1.5 px a unit, as ours

    frames = sorted(glob.glob(os.path.join(RUN, '3g1v_t*.png')))
    g_fr = os.path.join(RUN, '3g1v_t150.png')
    sp_fr = os.path.join(RUN, '3g1v_t138.png')
    rows = []
    for name, wm, fr, cur, new, h in (
            ('green', 'm126', g_fr, (c08['NOW_CORE'], c08['NOW_GLOW']), (gc, gg), (None, G_HALO)),
            ('star power', 'm073', sp_fr, (c08['NOW_SP_CORE'], c08['NOW_SP_GLOW']), (sc, sg), (halo, SP_HALO2))):
        cur_m = line_meas(*cur, best, h[0]).astype(int)
        new_m = line_meas(*new, best, h[1]).astype(int)
        key = 'g' if name == 'green' else 'sp'
        rows.append([tile(wor_crop(wm), f'WoR {name} peak {WOR[key]}'),
                     tile(np.asarray(run_crop(fr)).astype(float)[20:125], f'2.08 GAME {name} {MEAS[key + "208"]}'),
                     tile(game_render(*cur, 11, best, h[0]), f'2.08 model {tuple(int(v) for v in cur_m)}'),
                     tile(game_render(*new, 11, best, h[1]), f'PROPOSED {tuple(int(v) for v in new_m)}')])
    W = sum(t.width for t in rows[0]) + 50
    H = sum(max(t.height for t in r) for r in rows) + 120 + 20 * 9
    sheet = Image.new('RGB', (W, H), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), f'mock_line_cal_v1: the now line in game vs WoR (model "{best}", checked on 2.07 + 2.08 runs, mean '
                    f'|model - game| {best_err:.1f}); 1.5 px a unit, 3x', fill=(255, 255, 255))
    d.text((10, 28), f'PROPOSED green core {gc} glow {gg} + a green halo (as WoR); SP core {sc} glow {sg} + the SP halo refitted to WoR m073',
           fill=(255, 255, 255))
    y = 60
    for r in rows:
        x = 10
        for t in r:
            sheet.paste(t, (x, y))
            x += t.width + 10
        y += max(t.height for t in r) + 20
    ds = (0, 1, 2, 4, 6, 8, 12, 16, 20)
    def fmt(pr):
        return '  '.join(f'{d}:{int(pr[d][0])},{int(pr[d][1])},{int(pr[d][2])}' for d in ds)
    pg = np.median([model_profile(gc, gg, sd, best, G_HALO) for sd in SEEDS], 0)
    ps = np.median([model_profile(sc, sg, sd, best, SP_HALO2) for sd in SEEDS], 0)
    lines = ['profile across the line, by distance in units (r,g,b over the background; clean rows):',
             'WoR green (23 frames)  0:33,143,25  1:16,117,3  2:11,94,2  4:8,69,0  6:8,51,0  8:4,39,0  12:1,21,0  16:0,11,0  20:0,3,0',
             '2.08 green (game)      0:90,184,34  1:33,102,9  2:9,37,2  4:0,0,0  (a hairline, no glow)',
             'PROPOSED green (model) ' + fmt(pg),
             'WoR SP (m073)          0:30,188,169  1:25,178,162  2:24,146,138  4:14,106,104  6:16,93,93  8:14,80,80  12:3,44,47  16:1,26,25  20:0,13,12',
             '2.08 SP (game)         0:45,250,250  1:6,236,247  2:1,173,189  4:0,114,125  6:0,95,104',
             'PROPOSED SP (model)    ' + fmt(ps),
             'per-row peaks (bolt wobble taken out): WoR green 38,149,28 / proposed 37,146,31; WoR SP 34,196,174 / proposed 34,191,173.',
             'Not changed here: the WoR bolt zigzags ~3x ours (0.86 vs 0.26 units); the WoR highway turns dark blue in star power (0,0,41).']
    for i, t in enumerate(lines):
        d.text((10, y + 10 + 20 * i), t, fill=(230, 230, 230))
    sheet.save(OUT)
    print('wrote', OUT, len(frames), 'frames in the run')


if __name__ == '__main__':
    main()
