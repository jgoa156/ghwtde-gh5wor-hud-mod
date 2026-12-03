"""Mock (2026-12-03, user: "you didnt fix the blur on the left of the green vocal strike line"): the green now line's
halo (WoR_HUD_vnow_ghalo, wor_vocals._now_ghalo) without its long trailing side. Works on a run's frames (Add blend:
the halo's light is subtracted exactly and replaced), WoR's band video for reference.
  A: the halo's left side = the mirror of its right side (a tight, symmetric glow)
  B: the halo's left side at half
usage: python tools/mock_nowline_blur_v1.py <run dir> <out.png> [t039 t059 ...]"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
import wor_vocals as V

WOR = r'C:\Users\rockb\OneDrive\Videos\GH\WOR Full Band.mp4'
X0, X1, Y0, Y1 = 760, 1100, 30, 240          # crop in our 2560x1080 frames (px)
ZOOM = 3


def halo_light():
    """the halo's light by canvas units from its centre: (d, RGB)"""
    h = np.asarray(V._now_ghalo()).astype(float)[0]
    w = h.shape[0]
    d = (np.arange(w) + .5) / w * V.NOW_G_HALO_W - V.NOW_G_HALO_W / 2
    return d, h[:, :3] * h[:, 3:] / 255.0


def variant(light, d, kind):
    out = light.copy()
    left = d < 0
    if kind == 'A':
        for c in range(3):
            out[left, c] = np.interp(-d[left], d, light[:, c])
    elif kind == 'B':
        out[left] *= 0.5
    return out


def line_x(a):
    """the line's static x (px): the mean of each strip row's green peak near the needle"""
    g = a[100:230, 880:960, 1].astype(float)
    return 880 + g.argmax(1).mean()


def apply(a, cx, d, old, new):
    """our frame with the halo's light old -> new (Add blend), columns by canvas distance from cx"""
    a = a.astype(float).copy()
    xs = np.arange(a.shape[1])
    du = (xs - cx) / 1.5
    for c in range(3):
        delta = np.interp(du, d, new[:, c] - old[:, c], left=0, right=0)
        # the halo's rows: it starts under the top line (measured on t039: row 105 at about half, full from 106)
        a[105, :, c] += 0.5 * delta
        a[106:240, :, c] += delta[None, :]
    return a.clip(0, 255).astype(np.uint8)


def wor_crop(t):
    import cv2
    cap = cv2.VideoCapture(WOR)
    cap.set(cv2.CAP_PROP_POS_FRAMES, round(t * cap.get(cv2.CAP_PROP_FPS)))
    ok, f = cap.read()
    im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    # the same canvas window as our crop: canvas x (X0-320)/1.5 .., y Y0/1.5 ..
    box = ((X0 - 320) / 1.5, Y0 / 1.5, (X1 - 320) / 1.5, Y1 / 1.5)
    return im.crop(tuple(round(v) for v in box)).resize(((X1 - X0) * ZOOM, (Y1 - Y0) * ZOOM), Image.BICUBIC)


def main():
    run, out = sys.argv[1], sys.argv[2]
    ts = sys.argv[3:] or ['t039', 't059']
    d, light = halo_light()
    cols = [('WoR', None), ('ours now (2.20)', None), ('A: left = mirror of right', 'A'), ('B: left halved', 'B')]
    tiles = []
    wor_ts = [120, 180, 60, 90]
    for i, t in enumerate(ts):
        a = np.asarray(Image.open(os.path.join(run, f'3g1v_{t}.png')).convert('RGB'))
        cx = line_x(a)
        row = [wor_crop(wor_ts[i % len(wor_ts)])]
        for _, kind in cols[1:]:
            b = a if kind is None else apply(a, cx, d, light, variant(light, d, kind))
            row.append(Image.fromarray(b).crop((X0, Y0, X1, Y1)).resize(((X1 - X0) * ZOOM, (Y1 - Y0) * ZOOM),
                                                                         Image.NEAREST))
        tiles.append((t, row))
    tw, th = (X1 - X0) * ZOOM, (Y1 - Y0) * ZOOM
    sheet = Image.new('RGB', (tw * 4 + 30, (th + 26) * len(tiles) + 30), (24, 24, 24))
    dr = ImageDraw.Draw(sheet)
    for j, (name, _) in enumerate(cols):
        dr.text((10 + j * (tw + 10), 8), name, fill=(255, 255, 255))
    for i, (t, row) in enumerate(tiles):
        y = 26 + i * (th + 26)
        for j, im in enumerate(row):
            sheet.paste(im, (10 + j * (tw + 10), y))
        dr.text((10 + tw + 10, y + th + 6), f'run frame {t} (3g1v, Deadbolt); WoR band video {wor_ts[i % len(wor_ts)]} s',
                fill=(200, 200, 200))
    sheet.save(out)
    # the profiles, for the handoff
    for kind in ('now', 'A', 'B'):
        L = light if kind == 'now' else variant(light, d, kind)
        print(kind.ljust(4), ' '.join(f'{dd:+d}:{np.interp(dd, d, L[:, 1]):4.0f}' for dd in (-20, -16, -13, -10, -8, -6, -4, -2, 0, 2, 4, 6)))


if __name__ == '__main__':
    main()
