"""Mock (nothing built): the vocal star power top glow mirrored about the screen centre (user 2026-12-02: "the star power
blur on top of the vocal highway should spread behind the meters too, so it is perfectly centered/mirrorred").

Now (2.17+, uw_glow_widen): the top glow (WoR_HUD_vsp_glow, 16:9 box canvas 386..1272 = from the meter panel's right
end, WoR's "nothing left of the panel's edge") is stretched on ultrawide to 386..1493.3 (x scale 1.25): it starts hard
at the now line / panel end (px ~899) and fades out at the right edge.
Mock: the glow spans the whole strip, canvas -213.3..1493.3 (px 0..2560), its right half (canvas 640..1493.3) as now
and its left half that half's mirror, so it is symmetric about the screen centre (px 1280); it draws behind the meter
panel (the panel's box and its star power tube cover it; the panel is opaque: its backing stays static over the run's
frames while the venue moves).
The glow's light is the calibrated model of mock_kick_glow_v1 (texture rgb x alpha, Add, drawn 0.7 units high).

usage: python tools/mock_top_glow_mirror_v1.py <out png>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import mock_kick_glow_v1 as K  # noqa: E402

RESULTS = os.path.join(os.path.dirname(_TOOLS), 'tests', 'results')
FRAMES = (('band-20261202-225926', '3g1v_t059'), ('band-20261202-225211', '3g1v_t060'))
EXT = K.EXT
TOP = ('WoR_HUD_vsp_glow', 386.0, 1493.3, 38.0, 102.0)   # as drawn now (run log: canvas x 386.0..1493.3)
# the meter panel in the 3g1v frames (px): its box and the star power tube along the top line under it
PANEL_BOXES = ((525, 43, 899, 96), (536, 96, 898, 106))


def panel_mask():
    m = np.zeros((1080, 2560, 1))
    for x0, y0, x1, y1 in PANEL_BOXES:
        m[y0:y1, x0:x1] = 1.0
    return m


def layers():
    """(now, mock) additive light of the top glow"""
    now = K.glow_layer(*TOP)
    mock = now.copy()
    mock[:, :1280] = now[:, ::-1][:, :1280]   # px x <- px 2559 - x (pixel centres mirrored about px 1280)
    mock = mock * (1.0 - panel_mask())
    return now, mock


def envelope(layer):
    """the glow's peak light per screen column (G channel, the brightest)"""
    return layer[:, :, 1].max(0)


def label(im, text, y=4, col=(255, 255, 0)):
    d = ImageDraw.Draw(im)
    d.rectangle([0, y - 2, 8 + 6 * len(text), y + 12], fill=(0, 0, 0))
    d.text((4, y), text, fill=col)


def marks(im, scale, y0, y1, ycap=None):
    """the now line (canvas 386 -> px 899), the screen centre (px 1280), the panel (px 525..899)"""
    d = ImageDraw.Draw(im)
    for x, col, txt in ((899, (255, 255, 0), 'now line / panel end'), (1280, (255, 0, 255), 'screen centre'),
                        (525, (0, 255, 0), 'panel start')):
        X = x * scale
        for yy in range(y0, y1, 6):
            d.line([(X, yy), (X, yy + 3)], fill=col)
        if ycap is not None:
            d.text((X + 3, ycap), txt, fill=col)


def plot(now, mock, w=1280, h=150):
    im = Image.new('RGB', (w, h + 40), (0, 0, 0))
    d = ImageDraw.Draw(im)
    s = w / 2560
    for env, col in ((envelope(now), (120, 120, 120)), (envelope(mock), (0, 255, 255))):
        pts = [(x * s, 20 + h - env[x] / 255.0 * h) for x in range(0, 2560, 2)]
        d.line(pts, fill=col, width=2)
    marks(im, s, 20, 20 + h, 20 + h + 4)
    label(im, 'the top glow\'s peak light per screen column: grey = now, cyan = mock (symmetric about the centre; zero '
              'where the panel covers it)', 2)
    return im


def main(out_png):
    now, mock = layers()
    rows = []
    for run, t in FRAMES:
        cur = np.asarray(Image.open(os.path.join(RESULTS, run, t + '.png')).convert('RGB')).astype(float)
        new = np.clip(cur - now + mock, 0, 255)
        for arr, text in ((cur, f'NOW {run[-6:]} {t} (2.19 / 2.19a): the top glow starts at the panel\'s end (px 899) '
                                f'and fades out at the right edge'),
                          (new, f'MOCK {run[-6:]} {t}: the top glow over the whole strip, mirrored about the screen '
                                f'centre (px 1280), behind the meter panel')):
            s = Image.fromarray(arr[0:330].astype(np.uint8)).resize((1280, 165), Image.LANCZOS)
            im = Image.new('RGB', (1280, 185), (0, 0, 0))
            im.paste(s, (0, 20))
            marks(im, 0.5, 20, 185)
            label(im, text, 2)
            rows.append(im)
        if run == FRAMES[0][0]:
            # the left half at 1:1 (px 0..1280), where the glow is new
            for arr, text in ((cur, 'NOW, px 0..1280 at 1:1'), (new, 'MOCK, px 0..1280 at 1:1')):
                im = Image.new('RGB', (1280, 200), (0, 0, 0))
                im.paste(Image.fromarray(arr[0:180, 0:1280].astype(np.uint8)), (0, 20))
                marks(im, 1.0, 20, 200)
                label(im, text, 2)
                rows.append(im)
    rows.append(plot(now, mock))
    H = sum(r.height for r in rows) + 6 * len(rows) + 24
    sheet = Image.new('RGB', (1280, H), (90, 0, 0))
    label(sheet, 'mock_top_glow_mirror_v1: vocal star power top glow, symmetric about the screen centre, behind the '
                 'meters (2560x1080 frames)', 4, (255, 255, 255))
    y = 24
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + 6
    sheet.save(out_png)
    e_now, e_mock = envelope(now), envelope(mock)
    print(out_png, sheet.size)
    for x in (0, 100, 200, 300, 400, 525, 700, 899, 1000, 1100, 1280, 1460, 1560, 1661, 1860, 2160, 2260, 2360, 2460, 2559):
        print(f'px {x:4d}: now {e_now[x]:6.1f}  mock {e_mock[x]:6.1f}  (mirror px {2559 - x}: {e_mock[2559 - x]:6.1f})')


if __name__ == '__main__':
    main(sys.argv[1])
