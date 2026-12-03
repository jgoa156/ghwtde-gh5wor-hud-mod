"""2.09 calibration + mock of the now line (user 2026-11-10 on mock_line_cal_v1: "proceed with everything, INCLUDING the 2
suggestions": the zigzag as WoR's, WoR's dark blue highway in star power).

1. the render model ('point', mock_line_cal_v1) re-checked with the 2.09 generator (4x, 128 wide) at 2.07 / 2.08's
   settings against both runs' clean measures;
2. the zigzag per state (wor_vocals.NOW_ZIG) solved so the bolt's wobble (mean offset of each row's brightest pixel from
   the line, 1 px a unit) is WoR's: green 0.56 units (23 plain frames), SP 0.86 (m073);
3. core / glow colours solved with the halos (green: NOW_G_HALO_*, SP: NOW_HALO_*) so the clean column peak is WoR's;
4. the sheet: WoR | 2.08 game | 2.09 model, green and star power (the SP rows over the blue layer, as WoR's).
Prints the constants for tools/wor_vocals.py.

usage: python tools/mock_line_cal_v2.py <2.08 run folder> <scratchpad with wor_mic/>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import mock_line_cal_v1 as M1  # noqa: E402  (argv: run, scratchpad)
import wor_vocals as wv  # noqa: E402

RUN, REF = M1.RUN, M1.REF
OUT = os.path.join(_TOOLS, '..', 'docs', 'mocks', 'mock_line_cal_v2.png')
U = 1.5
SEEDS = range(11, 11 + wv.NOW_FRAMES)
WOR_WOB = {'g': 0.56, 'sp': 0.86}
WOR_PEAK_ROW = {'g': (38, 149, 28), 'sp': (34, 196, 174)}
G_HALO = dict(rgb=wv.NOW_G_HALO_RGB, width=wv.NOW_G_HALO_W, prof=wv.NOW_G_HALO_PROF)
SP_HALO = dict(rgb=wv.NOW_HALO_RGB, width=wv.NOW_HALO_W, prof=wv.NOW_HALO_PROF)
HALO_208 = dict(rgb=(0, 205, 225), width=72.0, prof=((0, 0.62), (4, 0.56), (8, 0.37), (12, 0.28), (16, 0.21), (20, 0.16),
                                                    (24, 0.12), (28, 0.065), (32, 0.03), (36, 0.0)))


def lightning_208(core, halo, seed):
    """2.05-2.08's generator (64 x 256 over NOW_BOX's 28 units, shown at 0.32): for the model check on the runs"""
    import random
    from PIL import ImageFilter
    W, H = 64, 256
    kx = W / wv.NOW_BOX[2]
    rnd = random.Random(seed)
    pts, y = [], 0.0
    while y < H:
        pts.append((W / 2 + rnd.uniform(-2.2, 2.2) * kx, y))
        y += rnd.uniform(3, 7) * H / wv.NOW_BOX[3]
    pts.append((W / 2, H))

    def layer(width, blur, rgb, k):
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).line(pts, fill=255, width=max(1, round(width * kx)))
        m = m.filter(ImageFilter.GaussianBlur(blur * kx)).point(lambda v: min(255, int(v * k)))
        return Image.merge('RGBA', [Image.new('L', (W, H), c) for c in rgb] + [m])
    out = layer(6, 3.5, halo, 1.4)
    out.alpha_composite(layer(3, 1.2, halo, 2.0))
    out.alpha_composite(layer(1, 0.4, core, 2.5))
    return out


def render(core, glow, seed, zig, halo=None, frac=0.3, w_scale=None, bg=(0, 0, 0)):
    """the line as the game draws it (bilinear per pixel, Add) at 1.5 px a unit, 120 x 105 px, over bg; zig None = the
    2.08 generator at 0.32"""
    ws = wv.NOW_W_SCALE if w_scale is None else w_scale
    tex = lightning_208(core, glow, seed) if zig is None else wv._lightning(core, glow, seed, zig)
    t = np.asarray(tex).astype(float) / 255
    w_px, h_px = wv.NOW_BOX[2] * ws * U, wv.NOW_BOX[3] * U
    cx = 60 + frac
    a = np.zeros((int(h_px), 120, 3)) + np.array(bg, float)
    if halo:
        a += M1.halo_layer(120, cx, halo)[None, :, :]
    x0 = int(np.floor(cx - w_px / 2))
    s = M1.sample(t, w_px, int(h_px), cx - w_px / 2 - x0, 'point')
    lo = max(0, x0)
    n = min(s.shape[1] - (lo - x0), 120 - lo)
    a[:, lo:lo + n] += s[:, lo - x0:lo - x0 + n, :3] * s[:, lo - x0:lo - x0 + n, 3:] * 255
    return a.clip(0, 255)[20:125]


def down(a):
    return np.asarray(Image.fromarray(a.astype(np.uint8)).resize((80, 70), Image.LANCZOS)).astype(float)


def stats(core, glow, zig, halo=None, w_scale=None):
    """(column peak, per-row peak, wobble units) medians over the frames and sub-pixel places"""
    col, row, wob = [], [], []
    for sd in SEEDS:
        for f in (0.0, 0.33, 0.67):
            b = down(render(core, glow, sd, zig, halo, f, w_scale))
            k = int(b.sum(2).mean(0).argmax())
            col.append(b[:, k].mean(0))
            seg = b[:, k - 4:k + 5]
            idx = seg.sum(2).argmax(1)
            row.append(np.median(seg[np.arange(len(seg)), idx], 0))
            wob.append(np.abs(idx - 4).mean())
    return np.median(col, 0), np.median(row, 0), float(np.median(wob))


def solve_zig(core, glow, halo, target):
    lo, hi = 0.5, 6.0
    for _ in range(12):
        mid = (lo + hi) / 2
        if stats(core, glow, mid, halo)[2] < target:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2, 2)


def solve_col(core, glow, zig, halo, target):
    """core / glow per-channel factors so the mean of the column and the per-row peaks is WoR's (target: the two)"""
    target = (np.array(target[0], float) + np.array(target[1], float)) / 2
    k = np.ones(3)
    for _ in range(14):
        c = tuple(int(round(min(255, v * kk))) for v, kk in zip(core, k))
        g = tuple(int(round(min(255, v * kk))) for v, kk in zip(glow, k))
        st = stats(c, g, zig, halo)
        m = (st[0] + st[1]) / 2
        for ch in range(3):
            if m[ch] > 1:
                k[ch] *= (target[ch] / m[ch]) ** 0.8
        k = k.clip(0.0, 6.0)
    c = tuple(int(round(min(255, v * kk))) for v, kk in zip(core, k))
    g = tuple(int(round(min(255, v * kk))) for v, kk in zip(glow, k))
    return c, g


def profile(core, glow, zig, halo, bg=(0, 0, 0)):
    out = []
    for sd in SEEDS:
        b = down(render(core, glow, sd, zig, halo, 0.3, bg=bg)).mean(0) - np.array(bg, float)
        k = int(b.sum(1).argmax())
        n = min(k, len(b) - 1 - k, 30)
        p = np.zeros((31, 3))
        for d in range(n + 1):
            p[d] = (b[k - d] + b[k + d]) / 2
        out.append(p)
    return np.median(out, 0)


def main():
    # 1. the model, 2.09 generator at the old settings (sprite 0.32, zig 1)
    err = []
    for ver in ('2.07', '2.08'):
        c = M1.COL[ver]
        g = stats(c['NOW_CORE'], c['NOW_GLOW'], None, None, 0.32)[0]
        sp = stats(c['NOW_SP_CORE'], c['NOW_SP_GLOW'], None, HALO_208 if ver == '2.08' else None, 0.32)[0]
        mg, msp = M1.MEAS['g' + ver.replace('.', '')], M1.MEAS['sp' + ver.replace('.', '')]
        print(f'model {ver}: green {g.astype(int)} (game {mg})  SP {sp.astype(int)} (game {msp})')
        err += list(np.abs(g - mg)) + list(np.abs(sp - msp))
    e = float(np.mean(err))
    print(f'model check: mean |model - game| {e:.1f}')
    w08 = stats(M1.COL['2.08']['NOW_CORE'], M1.COL['2.08']['NOW_GLOW'], None, None, 0.32)[2]
    print('2.08 wobble (model)', round(w08, 2), '(game measured 0.26)')
    # 2 + 3, iterate: zig moves the column peak, colours the wobble barely
    gc, gg = wv.NOW_CORE, wv.NOW_GLOW
    sc, sg = wv.NOW_SP_CORE, wv.NOW_SP_GLOW
    for _ in range(2):
        zg = solve_zig(gc, gg, G_HALO, WOR_WOB['g'])
        zs = solve_zig(sc, sg, SP_HALO, WOR_WOB['sp'])
        gc, gg = solve_col(gc, gg, zg, G_HALO, (M1.WOR['g'], WOR_PEAK_ROW['g']))
        sc, sg = solve_col(sc, sg, zs, SP_HALO, (M1.WOR['sp'], WOR_PEAK_ROW['sp']))
    res = {}
    for key, c, g, z, h in (('g', gc, gg, zg, G_HALO), ('sp', sc, sg, zs, SP_HALO)):
        cp, rp, wb = stats(c, g, z, h)
        res[key] = (cp, rp, wb)
        print(f'{key}: zig {z} core {c} glow {g} -> column peak {cp.astype(int)} (WoR {M1.WOR[key]}), row peak '
              f'{rp.astype(int)} (WoR {WOR_PEAK_ROW[key]}), wobble {wb:.2f} (WoR {WOR_WOB[key]})')
    print(f"\nNOW_ZIG = {{'g': {zg}, 'sp': {zs}}}\nNOW_GLOW, NOW_CORE = {gg}, {gc}\nNOW_SP_GLOW, NOW_SP_CORE = {sg}, {sc}\n")
    # the sheet
    bg_sp = tuple(v * wv.SP_BG_A for v in wv.SP_BG_RGB)

    def tile(a, text):
        im = Image.fromarray(a.astype(np.uint8))
        im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
        out = Image.new('RGB', (im.width, im.height + 40), (24, 24, 24))
        out.paste(im, (0, 40))
        ImageDraw.Draw(out).text((6, 4), text, fill=(255, 255, 90))
        return out

    def wor_crop(m):
        a = np.asarray(Image.open(os.path.join(REF, 'wor_mic', m + '.png')).convert('RGB')).astype(float)[512:582, 299:499]
        k = int(np.median(a.sum(2), 0).argmax())
        return np.asarray(Image.fromarray(a[:, max(0, k - 40):k + 40].astype(np.uint8)).resize((120, 105), Image.LANCZOS)).astype(float)

    def run_crop(t):
        return np.asarray(Image.open(os.path.join(RUN, f'3g1v_t{t}.png')).convert('RGB').crop((869, 120, 989, 225))).astype(float)

    rows = [[tile(wor_crop('m126'), 'WoR green (m126)'), tile(run_crop('150'), '2.08 GAME green'),
             tile(render(gc, gg, 11, zg, G_HALO), 'PROPOSED 2.09 green, frame 0'),
             tile(render(gc, gg, 14, zg, G_HALO), 'PROPOSED 2.09 green, frame 3')],
            [tile(wor_crop('m073'), 'WoR star power (m073)'), tile(run_crop('138'), '2.08 GAME star power'),
             tile(render(sc, sg, 11, zs, SP_HALO, bg=bg_sp), 'PROPOSED 2.09 SP + blue highway'),
             tile(render(sc, sg, 14, zs, SP_HALO, bg=bg_sp), 'PROPOSED 2.09 SP, frame 3')]]
    pg = profile(gc, gg, zg, G_HALO)
    ps = profile(sc, sg, zs, SP_HALO)
    ds = (0, 1, 2, 4, 6, 8, 12, 16, 20)

    def fmt(pr):
        return '  '.join(f'{d}:{int(pr[d][0])},{int(pr[d][1])},{int(pr[d][2])}' for d in ds)
    lines = [f'render model (2.08 generator) on the 2.07 + 2.08 runs: mean |model - game| {e:.1f}; 2.08 wobble model {w08:.2f} (game 0.26)',
             'profile across the line, by distance in units (r,g,b over the background; clean rows):',
             'WoR green (23 frames)  0:33,143,25  1:16,117,3  2:11,94,2  4:8,69,0  6:8,51,0  8:4,39,0  12:1,21,0  16:0,11,0  20:0,3,0',
             'PROPOSED green         ' + fmt(pg),
             'WoR SP (m073)          0:30,188,169  1:25,178,162  2:24,146,138  4:14,106,104  6:16,93,93  8:14,80,80  12:3,44,47  16:1,26,25  20:0,13,12',
             'PROPOSED SP            ' + fmt(ps),
             f'per-row peak / wobble: WoR green {WOR_PEAK_ROW["g"]} / {WOR_WOB["g"]}  proposed {tuple(int(v) for v in res["g"][1])} / {res["g"][2]:.2f};'
             f'  WoR SP {WOR_PEAK_ROW["sp"]} / {WOR_WOB["sp"]}  proposed {tuple(int(v) for v in res["sp"][1])} / {res["sp"][2]:.2f}  (2.08: 0.26)',
             f'star power highway: a blue layer {wv.SP_BG_RGB} at {wv.SP_BG_A} over the background -> {tuple(round(v) for v in bg_sp)} '
             '(WoR m073 0,0,41), faded in / out with star power like the halo']
    W = sum(t.width for t in rows[0]) + 50
    H = sum(max(t.height for t in r) for r in rows) + 80 + 20 * len(lines) + 20
    sheet = Image.new('RGB', (W, H), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), 'mock_line_cal_v2 (2.09): calibrated line colours + the green glow + the SP halo refit (mock_line_cal_v1), '
                    'the zigzag as WoR, the blue star power highway; 1.5 px a unit, 3x', fill=(255, 255, 255))
    d.text((10, 28), f'green: zig {zg}x core {gc} glow {gg}; star power: zig {zs}x core {sc} glow {sg}', fill=(255, 255, 255))
    y = 56
    for r in rows:
        x = 10
        for t in r:
            sheet.paste(t, (x, y))
            x += t.width + 10
        y += max(t.height for t in r) + 16
    for i, t in enumerate(lines):
        d.text((10, y + 4 + 20 * i), t, fill=(230, 230, 230))
    sheet.save(OUT)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
