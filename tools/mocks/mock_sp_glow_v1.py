"""Mock: the star power now line's glow recalibrated (user 2026-11-11: "Yes, mock it", after the 2.09 re-run showed the
SP glow brighter than WoR's once WoR_sp_bg went under it).

Findings:
- the render model (mock_line_cal_v2.render: bolt + halo + the blue layer) reproduces the 2.09 z 0.3 game run within
  0.9 (mean |err|, G and B, 0..20 units from the line): the model can be trusted for the solve;
- WoR reference: m073 only (the one clean star power frame: no note near the line, the blue highway behind; the other
  "cyan" frames are cutscenes m127-m130, a yellow note m092, or notes / fills glowing beside the line);
- measure: clean rows, the median of each column k +- d (both sides averaged), minus the far background (45..70 units
  out); the game's frames 1.5 px a unit downscaled to 1 px a unit, WoR's 720p as is;
- 2.09 against m073: the bolt matches at the line (1.07x) but the glow from 2 units out is 1.3-1.5x WoR's.
Proposed: the halo's alpha per distance (and its colour) solved to m073's residual over the bolt; the bolt's core
(G, B) x1.5 and its own glow x1.1 so the bolt's per-row peak stays WoR's (34,196,174) with less halo under it.

usage: python tools/mock_sp_glow_v1.py <2.09 z 0.3 run> <folder with wor_mic/>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

RUN_ARG, REF = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], RUN_ARG, REF]
_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import line_measure as lm  # noqa: E402
import measure_209 as M  # noqa: E402
import mock_line_cal_v2 as L2  # noqa: E402  (argv: run, scratchpad)
import wor_vocals as wv  # noqa: E402

OUT = os.path.join(_TOOLS, '..', 'docs', 'mocks', 'mock_sp_glow_v1.png')
D = list(range(25))
KNOTS = [0, 2, 4, 6, 8, 10, 12, 14, 16, 20, 24, 28, 32]
NEW_CORE, NEW_GLOW = (30, 111, 78), (0, 70, 50)
NEW_HALO_RGB = (29, 197, 205)
NEW_HALO_PROF = ((0, .545), (2, .45), (4, .359), (6, .316), (8, .264), (10, .207), (12, .172), (14, .141), (16, .102),
                 (20, .054), (24, .03), (28, .012), (32, 0))
ZIG = wv.NOW_ZIG['sp']
OLD_CORE, OLD_GLOW = (30, 74, 52), (0, 64, 45)                 # 2.10 (wor_vocals now holds 2.11's)
OLD_HALO = dict(rgb=(30, 205, 205), width=64.0, prof=((0, 0.62), (2, 0.60), (4, 0.50), (6, 0.44), (8, 0.38), (10, 0.30),
                                                     (12, 0.21), (16, 0.125), (20, 0.06), (24, 0.024), (28, 0.01), (32, 0.0)))
BG = tuple(v * wv.SP_BG_A for v in wv.SP_BG_RGB)


def prof(c, far):
    lum = c.sum(2)
    k = int(np.median(lum, 0).argmax())
    if k < 26 or k + 26 > c.shape[1]:
        return None
    side = np.concatenate([c[:, k - 14:k - 6], c[:, k + 6:k + 14]], 1)
    clean = side.sum(2).max(1) < 300
    if clean.sum() < 15:
        return None
    b = c[clean]
    return np.array([(np.median(b[:, k + d], 0) + np.median(b[:, k - d], 0)) / 2 for d in D]) - np.array(far, float)


def wor_m073():
    c = np.asarray(Image.open(os.path.join(REF, 'wor_mic', 'm073.png')).convert('RGB')).astype(float)[512:582, 299:499]
    k = int(np.median(c.sum(2), 0).argmax())
    far = np.median(np.concatenate([c[:, k - 70:k - 45], c[:, k + 45:k + 70]], 1).reshape(-1, 3), 0)
    return prof(c, far)


def game(run):
    out, best = [], None
    for name, a in M.frames(run):
        c = a[M.CROP[1]:M.CROP[3], M.CROP[0]:M.CROP[2]]
        c1 = np.asarray(Image.fromarray(c.astype(np.uint8)).resize((80, 70), Image.LANCZOS)).astype(float)
        r = lm.frame_line(c1)
        if r and lm.classify(r[0]) == 'sp':
            p = prof(c1, M.sp_bg(a))
            if p is not None:
                out.append(p)
                if best is None and M.star(a) is None:
                    best = c
    return np.median(out, 0), best


def model(core, glow, halo):
    out = []
    for sd in L2.SEEDS:
        for f in (0.0, 0.33, 0.67):
            p = prof(L2.down(L2.render(core, glow, sd, ZIG, halo, f, bg=BG)), BG)
            if p is not None:
                out.append(p)
    return np.median(out, 0)


def main():
    halo_old = OLD_HALO
    halo_new = dict(rgb=NEW_HALO_RGB, width=wv.NOW_HALO_W, prof=NEW_HALO_PROF)
    T = wor_m073()
    G, gframe = game(RUN_ARG)
    m_old = model(OLD_CORE, OLD_GLOW, halo_old)
    m_new = model(NEW_CORE, NEW_GLOW, halo_new)
    row_new = L2.stats(NEW_CORE, NEW_GLOW, ZIG, halo_new)[1]
    e = lambda a, b: float(np.abs(a[:21, 1:] - b[:21, 1:]).mean())  # noqa: E731
    print(f'model vs game (2.09): {e(m_old, G):.1f}   2.09 game vs WoR m073: {e(G, T):.1f}   proposed vs m073: {e(m_new, T):.1f}')
    print('row peak proposed', row_new.round(0), 'WoR', L2.WOR_PEAK_ROW['sp'])

    def tile(a, text, k=3):
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        im = im.resize((int(im.width * k), int(im.height * k)), Image.NEAREST)
        out = Image.new('RGB', (im.width, im.height + 30), (24, 24, 24))
        out.paste(im, (0, 30))
        ImageDraw.Draw(out).text((6, 6), text, fill=(255, 255, 90))
        return out

    wor = Image.open(os.path.join(REF, 'wor_mic', 'm073.png')).convert('RGB').crop((365, 512, 445, 582))
    wor = np.asarray(wor.resize((120, 105), Image.LANCZOS)).astype(float)
    tiles = [tile(wor, 'WoR m073 (720p, scaled)'), tile(gframe, '2.10 GAME (z 0.3 run)'),
             tile(L2.render(OLD_CORE, OLD_GLOW, 13, ZIG, halo_old, 0.3, bg=BG), '2.10 model'),
             tile(L2.render(NEW_CORE, NEW_GLOW, 13, ZIG, halo_new, 0.3, bg=BG), 'PROPOSED')]
    # profile chart: G and B excess vs distance
    cw, ch = 760, 330
    chart = Image.new('RGB', (cw, ch), (16, 16, 16))
    d = ImageDraw.Draw(chart)
    x0, y0, sx, sy = 50, ch - 30, (cw - 70) / 24, (ch - 60) / 200
    for v in range(0, 201, 50):
        d.line([(x0, y0 - v * sy), (cw - 20, y0 - v * sy)], fill=(50, 50, 50))
        d.text((8, y0 - v * sy - 6), str(v), fill=(150, 150, 150))
    for u in range(0, 25, 4):
        d.text((x0 + u * sx - 4, y0 + 8), str(u), fill=(150, 150, 150))
    series = [(T, (255, 255, 255), 'WoR m073'), (G, (230, 80, 80), '2.10 game'), (m_new, (80, 230, 120), 'proposed')]
    for chn, dash in ((1, 0), (2, 1)):
        for p, col, _ in series:
            pts = [(x0 + u * sx, y0 - p[u, chn] * sy) for u in D]
            for i in range(len(pts) - 1):
                if dash and i % 2:
                    continue
                d.line([pts[i], pts[i + 1]], fill=col, width=2)
    lx = 470
    for i, (_, col, name) in enumerate(series):
        d.line([(lx, 20 + i * 18), (lx + 30, 20 + i * 18)], fill=col, width=2)
        d.text((lx + 36, 14 + i * 18), name, fill=col)
    d.text((lx, 20 + 3 * 18), 'solid G, dashed B; excess over the far bg', fill=(180, 180, 180))
    d.text((x0, 6), 'units from the line ->', fill=(150, 150, 150))
    W = sum(t.width for t in tiles) + 10 * (len(tiles) + 1)
    H = 60 + max(t.height for t in tiles) + 20 + ch + 20
    sheet = Image.new('RGB', (max(W, cw + 20), H), (24, 24, 24))
    dr = ImageDraw.Draw(sheet)
    dr.text((10, 8), 'mock_sp_glow_v1: the star power line glow (1.5 px a unit, 3x)', fill=(255, 255, 255))
    dr.text((10, 26), f'glow {OLD_HALO["rgb"]} a0 .62 -> {NEW_HALO_RGB} a0 .545 (x0.70-0.75 from 4 units out); bolt core {OLD_CORE} -> {NEW_CORE}, '
                      f'glow {OLD_GLOW} -> {NEW_GLOW}', fill=(255, 255, 255))
    dr.text((10, 42), f'mean |err| vs WoR m073 (G, B, 0..20 units): 2.10 game {e(G, T):.1f} -> proposed {e(m_new, T):.1f}; '
                      f'bolt row peak {tuple(int(v) for v in row_new)} (WoR {L2.WOR_PEAK_ROW["sp"]})', fill=(255, 255, 255))
    x = 10
    for t in tiles:
        sheet.paste(t, (x, 60))
        x += t.width + 10
    sheet.paste(chart, (10, 60 + max(t.height for t in tiles) + 20))
    sheet.save(OUT)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
