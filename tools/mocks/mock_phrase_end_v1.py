"""Mock v1: no phrase-end burst on the vocal highway (user 2026-11-10 on run band-20261110-135230 t144, "Look into it",
then "Yes, mock it").

The green blob (t144) and the green column before it (t142) are the game's phrase-end effect: vocal_phrase_qualities /
the theme's list (field 0x2b2e42e6, the DE's ad5f7542) picks vocals_end_phrase_GOOD_comet_fx for AVERAGE / SOLID /
EXCELLENT (Drumhit1 streaks + a Spark01 burst, tinted with the grade's rgba: EXCELLENT 0,255,0) and BAD_comet_fx
(red sparks) for SLOPPY / ROUGH. WoR's own table uses vocals_end_phrase_NO_fx on every grade (WoR m041 / m060:
EXCELLENT!, nothing at the now line). Proposed: our theme's list = the DE table with fx_script NO_fx on every row.

The "proposed" frames are the run's frames with the additive green taken back out (g -> max(r, b) inside the
effect's box) and the now line redrawn from a clean t146 row; the grade text in the panel is kept.

usage: python tools/mock_phrase_end_v1.py <run folder> <folder holding wor_mic/>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

RUN, WOR_DIR = sys.argv[1], sys.argv[2]
_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
OUT = os.path.join(_TOOLS, '..', 'docs', 'mocks', 'mock_phrase_end_v1.png')
CROP = (600, 0, 1600, 330)             # the vocal highway around the now line (2560x1080 frames)
LINE = (925, 935)                      # the now line column (px)
# the effect's box per frame (px): (x0, y0, x1, y1); above PANEL_Y the box starts right of the grade text
BOX = {'t142': (880, 0, 990, 330), 't144': (830, 60, 1050, 240)}
PANEL_Y, PANEL_X = 96, 895
HW_Y = (110, 236)                      # the now line's rows between its two triangles (px)
LINE_ROW = 200                         # a t146 row where the line has no note on it


def frame(t):
    return Image.open(os.path.join(RUN, f'3g1v_{t}.png')).convert('RGB')


def clean(t):
    a = np.asarray(frame(t)).astype(np.int16).copy()
    # the now line's own pixels: one clean row of t146 (no note there), laid back over the highway rows
    line = np.asarray(frame('t146')).astype(np.int16)[LINE_ROW, LINE[0]:LINE[1]]
    x0, y0, x1, y1 = BOX[t]
    for y in range(y0, y1):
        xs = max(x0, PANEL_X) if y < PANEL_Y else x0
        seg = a[y, xs:x1]
        seg[:, 1] = np.minimum(seg[:, 1], np.maximum(seg[:, 0], seg[:, 2]))
        if HW_Y[0] <= y < HW_Y[1]:
            a[y, LINE[0]:LINE[1]] = np.maximum(a[y, LINE[0]:LINE[1]], line)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def font(n):
    for f in ('arialbd.ttf', 'arial.ttf'):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            pass
    return ImageFont.load_default()


def label(im, text):
    d = ImageDraw.Draw(im)
    f = font(20)
    w = d.textlength(text, font=f)
    d.rectangle((0, 0, w + 12, 28), fill=(0, 0, 0))
    d.text((6, 3), text, fill=(255, 255, 0), font=f)
    return im


def main():
    tiles = [
        [label(frame('t142').crop(CROP), 'NOW t142: the streaks (green column)'),
         label(frame('t144').crop(CROP), 'NOW t144: the burst (EXCELLENT green)')],
        [label(clean('t142').crop(CROP), 'PROPOSED t142: no streaks'),
         label(clean('t144').crop(CROP), 'PROPOSED t144: no burst')],
    ]
    wor = []
    for m in ('m041', 'm060'):
        w = Image.open(os.path.join(WOR_DIR, 'wor_mic', m + '.png')).convert('RGB')
        # WoR video 1280 wide = our 16:9 area (1920 px): x 1.5; our crop maps to WoR (CROP - 320) / 1.5, y / 1.5 + 440
        box = (int((CROP[0] - 320) / 1.5) + 60, 440, int((CROP[2] - 320) / 1.5) + 60, 660)
        wor.append(label(w.crop(box).resize((CROP[2] - CROP[0], CROP[3] - CROP[1]), Image.LANCZOS),
                         f'WoR {m}: EXCELLENT!, nothing at the now line'))
    tiles.append(wor)
    tw, th = CROP[2] - CROP[0], CROP[3] - CROP[1]
    head = 70
    sheet = Image.new('RGB', (2 * tw + 3 * 8, head + 3 * th + 4 * 8), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), 'mock_phrase_end_v1: the phrase-end burst off (fx_script = vocals_end_phrase_NO_fx on every grade, as WoR)',
           fill=(255, 255, 255), font=font(24))
    d.text((10, 40), 'Grade text, its colour, the border flash and scoring unchanged. Run band-20261110-135230; '
           'proposed frames edited from the run.', fill=(200, 200, 200), font=font(18))
    for r, row in enumerate(tiles):
        for c, im in enumerate(row):
            sheet.paste(im, (8 + c * (tw + 8), head + 8 + r * (th + 8)))
    sheet.save(OUT)
    print(os.path.abspath(OUT), sheet.size)


if __name__ == '__main__':
    main()
