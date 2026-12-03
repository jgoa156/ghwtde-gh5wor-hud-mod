"""Mock v1 (user 2026-11-10 on 2.07: "the 2 left and right highways in 3 highways are slipping slightly out of frame,
we also need a full color calibration on vocals to make sure we get the correct yellow tone, as well as the correct
star power strike line color and opacity; also you still didn't add the blur to the trailing already past portions of
notes (including past notes as well)").

A. 3 highways. WoR b020 (ring centres, 1920-wide 16:9): highways at +-607 px = +-405 canvas units (the DE's stock
   x_offset_p3 x 1.8), rings 95 px apart. Ours (run band-20261110-223324 t120): +-648 px (+-432: x_offset_p3 + SEP3
   15.0), rings 100.5 px apart. WoR's three highways are 0.945 as wide and glued; ours were glued by moving the outer
   two out (SEP3 15), which puts their bottom corners ~9 canvas units outside the 16:9 frame. Proposed: highway_guitar3's
   widths x 0.945 (top width, gem / nowbar / string / whammy / drum-fill / sidebar widths) and SEP3 15.0 -> 3.4 so the
   borders still meet at canvas y 717 (as the 2-highway ones): the outer corners ~22 units inside the frame.
   Mock: each highway's part of the frame scaled 0.945 across about its centre and moved to the new centre (the
   clipped outer corner rows filled from the highway's mirror side); the side pieces follow their borders.
B. Colours (medians over the WoR video frames wor_mic, 720p; ours over the run's frames):
   sung fill          WoR 255,255,54     ours 255,244,60
   SP sung fill       WoR 56,255,255     ours 165,255,255
   green line core    WoR 87,175,31      ours 82,194,69
   SP line core       WoR 49,206,216     ours 137,211,231; WoR's halo ~11 units half-width at half height (tail to
                      ~32 units), ours < 4 units: in WoR the SP line glows wide.
C. The sung trail: in WoR the stretch just sung swells behind the now line (height 23-28 units 8 units back, 22-24 at
   30, 16-19 at 60, 14-16 = the note's at 100) and is blurred; in star power cyan-white. Past sung notes: soft edges
   (WoR's 10-90 % rise ~4 units on its past fills). Proposed: a trail sprite on the fill being sung, 1 + 0.75 (1 - d/85)
   the note's inside height at d units behind the line, blurred 2 units, fading out over 0.25 s once the stretch ends;
   the sung fill soft on all four edges (1.5-unit blur, ends included).

usage: python tools/mock_vocal_cal_v1.py <run folder (2.07)> <scratchpad with wor_mic/ and wor_band/>
"""
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
RUN, REF = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], RUN, REF]
import wor_vocals as wv  # noqa: E402
import mock_notes_v2 as m2  # noqa: E402
import mock_notes_v3 as m3  # noqa: E402

OUT = os.path.join(_TOOLS, '..', 'docs', 'mocks', 'mock_vocal_cal_v1.png')
U = 1.5

# ---------- A. 3 highways
K3 = 0.945
OLD_SH, NEW_SH = 432.0, 411.2            # canvas units: (225 + 15) x 1.8; (225 + 3.4) x 1.8


def px(x):
    return 320 + x * U


def section_a():
    fr = np.asarray(Image.open(os.path.join(RUN, '3g1v_t120.png')).convert('RGB')).astype(float)
    out = fr.copy()
    Y0 = 560                              # rows from the guitar highways' tops down
    out[Y0:, 320:2240] = 0
    cx_old = [px(640 - OLD_SH), px(640), px(640 + OLD_SH)]
    cx_new = [px(640 - NEW_SH), px(640), px(640 + NEW_SH)]
    bounds = [(320, (cx_old[0] + cx_old[1]) / 2), ((cx_old[0] + cx_old[1]) / 2, (cx_old[1] + cx_old[2]) / 2),
              ((cx_old[1] + cx_old[2]) / 2, 2240)]
    for i in range(3):
        a, b = bounds[i]
        reg = fr[Y0:, :].copy()
        if i == 0:                        # the clipped corner (x < 320): the mirror of the right side
            for x in range(296, 320):
                xm = int(round(2 * cx_old[0] - x))
                if 0 <= x and xm < reg.shape[1]:
                    reg[:, x] = reg[:, xm]
            a = 296
        if i == 2:
            for x in range(2240, 2264):
                xm = int(round(2 * cx_old[2] - x))
                if x < reg.shape[1]:
                    reg[:, x] = reg[:, xm]
            b = 2264
        xs = np.arange(0, 2560)
        src = cx_old[i] + (xs - cx_new[i]) / K3          # each target column reads this source column
        ok = (src >= a) & (src < b)
        s0 = np.clip(np.floor(src).astype(int), 0, 2558)
        t = (src - s0)[None, :, None]
        samp = reg[:, s0] * (1 - t) + reg[:, s0 + 1] * t
        out[Y0:, ok & (xs >= 320) & (xs < 2240)] = samp[:, ok & (xs >= 320) & (xs < 2240)]
    out[:, :320] = 0
    out[:, 2240:] = 0
    wor = Image.open(os.path.join(REF, 'wor_band', 'b020.png')).convert('RGB').resize((1920, 1080))
    crop = (320, 520, 2240, 1080)
    t_now = Image.fromarray(fr.clip(0, 255).astype(np.uint8)).crop(crop)
    t_new = Image.fromarray(out.clip(0, 255).astype(np.uint8)).crop(crop)
    t_wor = wor.crop((0, 520, 1920, 1080))
    for im in (t_now, t_new):
        d = ImageDraw.Draw(im)
        d.line((0, 0, 0, im.height), fill=(255, 0, 255), width=3)
        d.line((im.width - 2, 0, im.width - 2, im.height), fill=(255, 0, 255), width=3)
    k = 0.5
    tiles = [m2.label(im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS), s) for im, s in (
        (t_now, 'NOW 2.07: outer corners cut at the 16:9 edge (magenta)'),
        (t_new, 'PROPOSED: 0.945 wide, SEP3 3.4 (glued, inside)'),
        (t_wor, 'WoR b020 (same scale)'))]
    return tiles


# ---------- B. colours
NEW_COL = dict(NOTE_RGB=(255, 255, 54), NOTE_CORE=(255, 255, 175), NOTE_GLOW=(255, 212, 35),
               PAINT_SP_RGB=(56, 255, 255), NOW_CORE=(165, 225, 70), NOW_GLOW=(40, 160, 10),
               NOW_SP_CORE=(110, 235, 245), NOW_SP_GLOW=(0, 200, 215))
# the separate SP halo sprite: alpha by distance from the line (units), WoR's halo above its background / 215
SP_HALO = dict(rgb=(0, 205, 225), width=72.0, prof=((0, 0.62), (4, 0.56), (8, 0.37), (12, 0.28), (16, 0.21), (20, 0.16),
                                                    (24, 0.12), (28, 0.065), (32, 0.03), (36, 0.0)))
OLD_COL = {k: getattr(wv, k) for k in NEW_COL}


def set_cols(c):
    for k, v in c.items():
        setattr(wv, k, v)
    m3._tex.clear()


def line_render(core, glow, halo=None, seed=11):
    """the now line sprite over black at screen size (13.4 x 153 px), plus the SP halo sprite when given"""
    w_px, h_px = wv.NOW_BOX[2] * wv.NOW_W_SCALE * U, wv.NOW_BOX[3] * U
    W = 200
    a = np.zeros((int(h_px), W, 3))
    if halo:
        hw = halo['width'] * U
        xs = np.arange(W) + 0.5 - W / 2
        dd, aa = zip(*halo['prof'])
        g = np.interp(np.abs(xs) / U, dd, aa)
        a += g[None, :, None] * np.array(halo['rgb'], float)[None, None, :] * (np.abs(xs) < hw / 2)[None, :, None]
    t = wv._lightning(core, glow, seed)
    s = np.asarray(t.resize((max(2, round(w_px)), int(h_px)), Image.BILINEAR)).astype(float) / 255
    x0 = W // 2 - s.shape[1] // 2
    al = s[..., 3:]
    a[:, x0:x0 + s.shape[1]] = a[:, x0:x0 + s.shape[1]] * (1 - al) + s[..., :3] * 255 * al
    return a.clip(0, 255)


def line_stats(a):
    lum = a.sum(2).mean(0)
    k = int(lum.argmax())
    core = a[:, k].mean(0)
    ex = (a[..., 1] + a[..., 2]).mean(0) / 2
    prof = [int(ex[k + int(d * U)]) if 0 <= k + int(d * U) < len(ex) else 0 for d in range(0, 40, 4)]
    return [int(v) for v in core], prof


def note_stats(p):
    """unsung outline median colour + sung fill colour on the 2.07 re-draw of t108 / the sung demo"""
    fr = np.asarray(Image.open(os.path.join(RUN, '..', 'band-20261110-204937', '3g1v_t108.png')).convert('RGB')).astype(float)
    sp = m2.sprites(fr)
    clean = m2.erase(fr, [s[3] for s in sp])
    a = clean.copy()
    for sx0, sx1, cy, _ in sp:
        m3.blit(a, m3.note_tex(m3.band((sx1 - sx0) / U), p), sx0, sx1 - sx0, cy)
    h = a[100:248, 960:2500].astype(int)
    m = (h[..., 0] > 170) & (h[..., 1] > 150) & (h[..., 2] < h[..., 0] * 0.55)
    return [int(v) for v in np.median(h[m], 0)]


# ---------- C. the trail + soft past fills
TRAIL_D, TRAIL_K, TRAIL_BLUR, PAST_BLUR = 85.0, 0.75, 2.0, 1.5


def sung_demo(p, trail, sp=False, w_px=900, h_px=150):
    """notes of 30 / 45 / 120 units back to back, the now line 70 units into the third; left of it sung"""
    a = np.zeros((h_px, w_px, 3))
    lens, cys = [30, 45, 160, 40], [75, 75, 75, 60]
    x = 120.0
    spr = []
    for L, cy in zip(lens, cys):
        spr.append((x, L * U, cy, m3.band(L)))
        x += L * U
    now = spr[2][0] + 70 * U
    for sx0, w, cy, i in spr:
        m3.blit(a, m3.note_tex(i, p), sx0, w, cy)
    col = np.array(wv.PAINT_SP_RGB if sp else wv.NOTE_RGB, float)
    fill_layer = np.zeros((h_px, w_px))
    for sx0, w, cy, i in spr:
        if sx0 >= now:
            continue
        fx0, fx1, iy0, iy1 = m3.fill_span(i, p)
        top = cy - m3.QUAD_H / 2
        lo, hi = sx0 + fx0 * w - wv.FILL_OVERLAP * U, sx0 + fx1 * w + wv.FILL_OVERLAP * U
        x0, x1 = max(lo, sx0), min(hi, now)
        y0, y1 = top + iy0 * m3.QUAD_H - p['fill_ov_y'] * U, top + iy1 * m3.QUAD_H + p['fill_ov_y'] * U
        m = np.zeros((h_px, w_px))
        m[int(round(y0)):int(round(y1)), int(round(x0)):int(round(x1))] = 1
        if trail:
            m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(PAST_BLUR * U))) / 255
        else:                              # 2.07: soft top / bottom only (FILL_SOFT smoothstep), hard ends
            m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur((0.01, wv.FILL_SOFT * U / 2)))) / 255
        fill_layer = np.maximum(fill_layer, m)
        if trail and x1 >= now - 1:        # the stretch being sung: the trail behind the line
            ih = (y1 - y0)
            tm = np.zeros((h_px, w_px))
            for xx in range(int(max(x0, now - TRAIL_D * U)), int(x1)):
                d = (now - xx) / U
                hh = ih * (1 + TRAIL_K * max(0.0, 1 - d / TRAIL_D)) / 2
                yc = (y0 + y1) / 2
                tm[int(round(yc - hh)):int(round(yc + hh)), xx] = 1
            tm = np.asarray(Image.fromarray((tm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(TRAIL_BLUR * U))) / 255
            fill_layer = np.maximum(fill_layer, tm)
    a = a * (1 - fill_layer[..., None]) + col[None, None, :] * fill_layer[..., None]
    if trail:                              # a whiter core along the trail's middle, as WoR's
        pass
    lc = (40, 200, 40) if not sp else (60, 210, 225)
    a[8:h_px - 8, int(now) - 1:int(now) + 2] = lc
    return a.clip(0, 255)


def font(n):
    return m2.font(n)


def main():
    # A
    ta = section_a()
    # B: numbers on renders
    set_cols(OLD_COL)
    old_line = line_render(wv.NOW_CORE, wv.NOW_GLOW)
    old_sp = line_render(wv.NOW_SP_CORE, wv.NOW_SP_GLOW)
    old_note = note_stats(m3.PROP)
    set_cols(NEW_COL)
    new_line = line_render(wv.NOW_CORE, wv.NOW_GLOW)
    new_sp = line_render(wv.NOW_SP_CORE, wv.NOW_SP_GLOW, SP_HALO)
    new_note = note_stats(m3.PROP)
    rep = [('green line core', '87,175,31', line_stats(old_line)[0], line_stats(new_line)[0]),
           ('SP line core', '49,206,216', line_stats(old_sp)[0], line_stats(new_sp)[0]),
           ('SP halo (G+B)/2 above bg, every 4 u', '133,120,79,60,45,34,25,14,7,0', line_stats(old_sp)[1], line_stats(new_sp)[1]),
           ('unsung outline median', '255,233,57', old_note, new_note),
           ('sung fill', '255,255,54', list(OLD_COL['NOTE_RGB']), list(NEW_COL['NOTE_RGB'])),
           ('SP sung fill', '56,255,255', '165,255,255 (measured)', list(NEW_COL['PAINT_SP_RGB']))]
    for r in rep:
        print(r)
    # B tiles: the lines side by side with WoR, 3x
    def line_tile(a, text):
        im = Image.fromarray(a.astype(np.uint8))
        return m2.label(im.resize((im.width * 2, im.height * 2), Image.LANCZOS), text)
    wsp = Image.open(os.path.join(REF, 'wor_mic', 'm045.png')).convert('RGB').crop((299, 505, 499, 590))
    wsp = wsp.resize((int(wsp.width * U * 2), int(wsp.height * U * 2)), Image.LANCZOS)
    wgr = Image.open(os.path.join(REF, 'wor_mic', 'm060.png')).convert('RGB').crop((299, 505, 499, 590))
    wgr = wgr.resize((int(wgr.width * U * 2), int(wgr.height * U * 2)), Image.LANCZOS)
    set_cols(OLD_COL)
    tb = [line_tile(old_line, 'NOW green'), line_tile(new_line, 'PROPOSED green'), m2.label(wgr, 'WoR green (m060)'),
          line_tile(old_sp, 'NOW SP'), line_tile(new_sp, 'PROPOSED SP (+ halo)'), m2.label(wsp, 'WoR SP (m045)')]
    # C: demo rows
    set_cols(OLD_COL)
    c_now = sung_demo(m3.PROP, False)
    c_now_sp = sung_demo(m3.PROP, False, sp=True)
    set_cols(NEW_COL)
    c_new = sung_demo(m3.PROP, True)
    c_new_sp = sung_demo(m3.PROP, True, sp=True)
    tc = []
    for a, s in ((c_now, 'NOW 2.07: sung'), (c_new, 'PROPOSED: trail + soft past fills, WoR yellow'),
                 (c_now_sp, 'NOW 2.07: sung in star power'), (c_new_sp, 'PROPOSED: star power')):
        im = Image.fromarray(a.astype(np.uint8)).crop((150, 20, 630, 130))
        tc.append(m2.label(im.resize((im.width * 2, im.height * 2), Image.LANCZOS), s))
    wt = []
    for m, box in (('m031', (210, 500, 410, 575)), ('m066', (210, 515, 410, 590)), ('m044', (170, 510, 420, 585)),
                   ('m121', (170, 500, 420, 575))):
        w = Image.open(os.path.join(REF, 'wor_mic', m + '.png')).convert('RGB').crop(box)
        wt.append(m2.label(w.resize((int(w.width * U * 2), int(w.height * U * 2)), Image.LANCZOS), f'WoR {m} (same scale)'))

    # sheet
    Wd = 1920 + 16
    rows = [('A. 3 highways: framing', [ta[0], ta[1], ta[2]], 1),
            ('B. Colours: the lines (2x, our sprite on black / WoR video)', tb, 3),
            ('C. Sung trail + soft past notes (2x; left of the now line sung)', tc, 2), ('   WoR (same scale)', wt, 3)]
    y = 230
    H = y
    for _, tiles, cols in rows:
        H += 40
        for j in range(0, len(tiles), cols):
            H += max(t.height for t in tiles[j:j + cols]) + 8
    sheet = Image.new('RGB', (Wd, H + 20), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), 'mock_vocal_cal_v1: 3-highway framing, vocal colour calibration, sung trail + soft past notes',
           fill=(255, 255, 255), font=font(28))
    yy = 48
    for x, t in ((420, 'WoR'), (800, 'NOW 2.07 (render)'), (1300, 'PROPOSED (render)')):
        d.text((x, yy), t, fill=(200, 200, 200), font=font(17))
    for name, w, o, n in rep:
        yy += 24
        d.text((10, yy), f'{name:36s}', fill=(210, 210, 210), font=font(17))
        d.text((420, yy), str(w), fill=(210, 210, 210), font=font(17))
        d.text((800, yy), str(o), fill=(210, 210, 210), font=font(17))
        d.text((1300, yy), str(n), fill=(255, 255, 0), font=font(17))
    for title, tiles, cols in rows:
        d.text((10, y + 8), title, fill=(255, 255, 255), font=font(22))
        y += 40
        for j in range(0, len(tiles), cols):
            x = 8
            for t in tiles[j:j + cols]:
                sheet.paste(t, (x, y))
                x += t.width + 8
            y += max(t.height for t in tiles[j:j + cols]) + 8
    sheet.save(OUT)
    print(os.path.abspath(OUT), sheet.size)


if __name__ == '__main__':
    main()
