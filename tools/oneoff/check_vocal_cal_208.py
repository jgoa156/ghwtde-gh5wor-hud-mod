"""2.08 build check against mock_vocal_cal_v1 (C + B): the sung demo of the mock (notes 30 / 45 / 160 / 40 units, the
now line 70 units into the third) drawn twice: the mock's own construction (blurred boxes) and the BUILT textures
(build/preview: WoR_HUD_vfill_*, WoR_HUD_vtrail_*, WoR_HUD_vnow_halo) laid out as the plugin lays them (vocal_fill /
vocal_trail: band by length, FILL_PAD / TRAIL_PAD, heights). Prints the largest alpha difference of each.

usage: python tools/check_vocal_cal_208.py <run folder (2.07)> <scratchpad with wor_mic/ and wor_band/>
"""
import math
import os
import sys

import numpy as np
from PIL import Image

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import mock_vocal_cal_v1 as mc  # noqa: E402  (reads argv: run folder, scratchpad)
import mock_notes_v2 as m2  # noqa: E402
import mock_notes_v3 as m3  # noqa: E402
import wor_vocals as wv  # noqa: E402

PREV = os.path.join(_TOOLS, '..', 'build', 'preview')
OUT = os.path.join(_TOOLS, '..', 'docs', 'mocks', 'check_2.08_vocal_cal.png')
U = m3.U


def tex(name, rgb):
    t = np.asarray(Image.open(os.path.join(PREV, name + '.png')).convert('RGBA')).astype(float) / 255
    t = t.copy()
    t[..., :3] = np.array(rgb, float) / 255
    return t


def built_demo(p, sp=False, w_px=900, h_px=150):
    """the mock's sung_demo, fills and trail from the built textures (plugin placement)"""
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
    col = wv.PAINT_SP_RGB if sp else wv.PAINT_RGB
    for sx0, w, cy, i in spr:
        if sx0 >= now:
            continue
        fx0, fx1, iy0, iy1 = m3.fill_span(i, p)
        top = cy - m3.QUAD_H / 2
        lo, hi = sx0 + fx0 * w - wv.FILL_OVERLAP * U, sx0 + fx1 * w + wv.FILL_OVERLAP * U
        x0, x1 = max(lo, sx0), min(hi, now)
        y0, y1 = top + iy0 * m3.QUAD_H - p['fill_ov_y'] * U, top + iy1 * m3.QUAD_H + p['fill_ov_y'] * U
        ln = (x1 - x0) / U                                    # units
        b = 0
        while b + 1 < len(wv.FILL_BANDS) and ln >= wv.FILL_BANDS[b + 1]:
            b += 1
        pad = wv.FILL_PAD * U
        m3.blit(a, tex(wv.FILL_TEXS[b], col), x0 - pad, x1 - x0 + 2 * pad, (y0 + y1) / 2, qh=y1 - y0 + 2 * pad)
        if x1 >= now - 1:                                      # the stretch being sung: its trail
            L = min(wv.TRAIL_D, ln)
            j = min(range(len(wv.TRAIL_LENS)), key=lambda k: abs(math.log(wv.TRAIL_LENS[k] / L)))
            tp = wv.TRAIL_PAD * U
            m3.blit(a, tex(wv.TRAIL_TEX[j], col), x1 - L * U - tp, L * U + 2 * tp, (y0 + y1) / 2,
                    qh=(y1 - y0) * (1 + wv.TRAIL_K) + 2 * tp)
    lc = (40, 200, 40) if not sp else (60, 210, 225)
    a[8:h_px - 8, int(now) - 1:int(now) + 2] = lc
    return a.clip(0, 255)


def halo_check():
    """the built halo texture's alpha profile against NOW_HALO_PROF"""
    t = np.asarray(Image.open(os.path.join(PREV, wv.NOW_HALO_TEX + '.png')).convert('RGBA')).astype(float)
    row = t[t.shape[0] // 2, :, 3] / 255
    d = np.abs((np.arange(len(row)) + 0.5) / len(row) * wv.NOW_HALO_W - wv.NOW_HALO_W / 2)
    dd, aa = zip(*wv.NOW_HALO_PROF)
    return float(np.abs(row - np.interp(d, dd, aa)).max()), [int(v) for v in t[t.shape[0] // 2, len(row) // 2, :3]]


def main():
    mc.set_cols(mc.NEW_COL)
    rows = []
    for sp in (False, True):
        mock = mc.sung_demo(m3.PROP, True, sp=sp)
        built = built_demo(m3.PROP, sp=sp)
        diff = np.abs(mock - built).max(2)
        print('star power' if sp else 'sung', 'max |mock - built| (0..255):', int(diff.max()),
              ' mean over the fills:', round(float(diff[diff > 0].mean()) if (diff > 0).any() else 0.0, 2))
        for a, s in ((mock, 'MOCK (approved)' + (' star power' if sp else '')),
                     (built, 'BUILT 2.08 textures, plugin layout' + (' star power' if sp else ''))):
            im = Image.fromarray(a.astype(np.uint8)).crop((150, 20, 630, 130))
            rows.append(m2.label(im.resize((im.width * 2, im.height * 2), Image.LANCZOS), s))
    print('halo: max alpha off the profile', *halo_check())
    print('colours: NOTE_RGB', wv.NOTE_RGB, 'PAINT_SP_RGB', wv.PAINT_SP_RGB, 'NOW_CORE', wv.NOW_CORE, 'NOW_SP_CORE', wv.NOW_SP_CORE)
    W = max(r.width for r in rows) * 2 + 30
    H = sum(r.height for r in rows[::2]) + 20 * 3
    sheet = Image.new('RGB', (W, H), (24, 24, 24))
    y = 10
    for k in range(0, len(rows), 2):
        sheet.paste(rows[k], (10, y))
        sheet.paste(rows[k + 1], (20 + rows[k].width, y))
        y += rows[k].height + 20
    sheet.save(OUT)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
