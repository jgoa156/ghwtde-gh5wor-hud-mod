"""Mock v1 of four HUD fixes (user 2026-11-10, after run band-20261110-125649, 2560x1080, 1.5 px per canvas unit):

  A. "fix the gradient on top of vocals (it seems not aligned, so it cuts abruptly in the end to the right)":
     our star power glow is WoR's sidebar01_glow01 turned the wrong way: dim at the now line, brightest at its right
     end, and that end is sliced at the 16:9 edge (px 2240) while the line runs on to 2560. WoR (WOR_microphone
     m044 / m046 / m114): brightest right after the now line, fading towards the right. Mock: the glow turned the
     other way, laid across the line's full (stretched) width like the lines (1280 units, the ultrawide add-on's
     full-width stretch), so it fades out to nothing at the screen's right edge.
  B. "the streak meters (xN boxes) on highways for 3 players are tilted": wor_mp places the 1-player multiplier on
     each band highway with the right rail's similarity map, rotation +7.08 deg on 3 highways (+3.14 on 2), so the
     disc and its digits lean clockwise; WoR's (WOR_full_band_gameplay b020) stand upright. Mock: the disc turned
     back 7.08 deg about its own centre (stick and lights stay on the rail).
  C. "align the fireball with the green strikeline and make it smaller, as well as adjust its color": ours sits
     9 units (13.5 px) right of the line, core ~11 units, orange edge (255,200,60 -> 255,90,0). WoR's is the sung
     trail's yellow head (255,255,51) on the line. Mock: centred on the line, 0.75x, WoR's yellow.
  D. "the star in place of the fireball should be bigger": ours ~16 units; mock 1.6x, centred on the line too.

Out: docs/mocks/mock_vocal_fixes_v1.png
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import sys
_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
ROOT = os.path.dirname(_TOOLS)
RUN = os.path.join(ROOT, 'tests', 'results', 'band-20261110-125649')
OUT = os.path.join(ROOT, 'docs', 'mocks', 'mock_vocal_fixes_v1.png')
GLOW_SRC = r'E:\Dev\ghwt\ghwor-extract\basic_gems_png\9ecd4133.png'
# WoR frames: ffmpeg -vf fps=0.5 of WOR_microphone_gameplay.mp4 (m%03d.png), fps=0.2 of WOR_full_band_gameplay.mp4
# (b%03d.png); argv[1] = the folder holding wor_mic/ and wor_band/
import sys
WOR_DIR = sys.argv[1] if len(sys.argv) > 1 else ''
WOR_MIC = os.path.join(WOR_DIR, 'wor_mic') if WOR_DIR else ''
WOR_BAND = os.path.join(WOR_DIR, 'wor_band') if WOR_DIR else ''

NOW_X = 929.5
GLOW_U0 = 0.30            # the glow's start, fraction of the screen width (under the vocal panel)
STREAK = [(857.6, 734.7), (1505.5, 734.6), (2153.6, 734.7)]
STREAK_R, STREAK_ROT = 30, 7.078
STAR_SRC = GLOW_SRC.replace('9ecd4133', '42235207')
BALL = (943.5, 165.5)     # t185
STAR = (943.0, 187.0)     # t184


def frame(t):
    return Image.open(os.path.join(RUN, f'3g1v_t{t}.png')).convert('RGB')


def label(img, text, size=22):
    d = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype('arialbd.ttf', size)
    except OSError:
        f = ImageFont.load_default()
    d.rectangle((0, 0, d.textlength(text, font=f) + 14, size + 8), fill=(20, 20, 20))
    d.text((7, 3), text, fill=(255, 220, 90), font=f)
    return img


# ---- A: the star power glow
def glow_profile():
    """the texture's long-axis alpha (row means, 128 rows: 0 at the dim end, the bright end near row 104..120)"""
    a = np.asarray(Image.open(GLOW_SRC).convert('RGBA'))[..., 3].astype(float)
    return a.mean(axis=1)


def fix_glow(im):
    a = np.asarray(im).astype(float)
    P = glow_profile()
    n = len(P)
    # ours: canvas 377..1529 (px 885.5..2613.5), turned so the dim end is left (the measured columns rise to the right)
    def cur(x):
        u = (x - 885.5) / 1728.0
        return np.interp(u * (n - 1), np.arange(n), P) if 0 <= u <= 1 else 0.0
    # the vertical profile (cyan above the grey line: g - r), from a column where the glow is strong
    ref = 2000
    v = (a[40:140, ref, 1] - a[40:140, ref, 0]) / cur(ref)
    # remove ours (it adds (0, g, g) over black and the grey line)
    band = a[40:140, 880:]
    extra = np.clip(band[..., 1] - band[..., 0], 0, None)
    band[..., 1] -= extra
    band[..., 2] -= np.clip(band[..., 2] - band[..., 0], 0, None)
    # the new one: the bright end at GLOW_U0, fading to nothing at the right edge
    xs = np.arange(880, a.shape[1])
    u = (xs / a.shape[1] - GLOW_U0) / (1 - GLOW_U0)
    H = np.where((u >= 0) & (u <= 1), np.interp((1 - np.clip(u, 0, 1)) * (n - 1), np.arange(n), P), 0.0)
    add = v[:, None] * H[None, :]
    band[..., 1] += add
    band[..., 2] += add
    a[40:140, 880:] = band
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ---- B: the streak meter discs upright
def fix_streak(im):
    out = im.copy()
    R = STREAK_R
    for cx, cy in STREAK:
        x0, y0 = int(round(cx)) - R - 4, int(round(cy)) - R - 4
        patch = im.crop((x0, y0, x0 + 2 * R + 8, y0 + 2 * R + 8))
        big = patch.resize((patch.width * 4, patch.height * 4), Image.BICUBIC)
        c = ((cx - x0) * 4, (cy - y0) * 4)
        big = big.rotate(STREAK_ROT, resample=Image.BICUBIC, center=c)
        rot = big.resize(patch.size, Image.LANCZOS)
        mask = Image.new('L', (patch.width * 4, patch.height * 4), 0)
        ImageDraw.Draw(mask).ellipse((c[0] - (R - 1) * 4, c[1] - (R - 1) * 4, c[0] + (R - 1) * 4, c[1] + (R - 1) * 4), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(4)).resize(patch.size, Image.LANCZOS)
        out.paste(rot, (x0, y0), mask)
    return out


# ---- C / D: the fireball and the star
def erase_blob(im, clean, c, r):
    """replace a disc around c with the same spot of a frame without it (t176: only the now line there)"""
    out = im.copy()
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=255)
    out.paste(clean, (0, 0), m.filter(ImageFilter.GaussianBlur(2)))
    return out


def ball(size, rgb_core, rgb_body, r_core, r_halo):
    """an additive glow ball: a solid core r_core px, a halo (sigma r_halo px)"""
    y, x = np.mgrid[0:size, 0:size] - (size - 1) / 2
    d = np.hypot(x, y)
    core = np.clip((r_core - d) / 1.5 + 0.5, 0, 1)
    halo = np.exp(-(d / r_halo) ** 2) * 0.8
    out = np.zeros((size, size, 3))
    hot = np.clip(1 - d / r_core, 0, 1) ** 1.5
    for i in range(3):
        out[..., i] = rgb_body[i] * np.maximum(halo, core) + (rgb_core[i] - rgb_body[i]) * hot
    return out


def add_layer(im, layer, c):
    a = np.asarray(im).astype(float)
    s = layer.shape[0]
    x0, y0 = int(round(c[0] - s / 2)), int(round(c[1] - s / 2))
    a[y0:y0 + s, x0:x0 + s] += layer
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def fix_ball(im, clean):
    m = erase_blob(im, clean, BALL, 26)
    # ours: core radius ~7.5 px (lum > 150), halo to ~15 px; mock 0.75x
    return add_layer(m, ball(60, (255, 255, 210), (255, 236, 40), 0.75 * 7.5, 0.75 * 12.0), (NOW_X, BALL[1]))


def fix_star(im, clean):
    """ours erased (keeping the now line), then WoR's Star03 stroke (the build's: inside 63 taken out) 1.6x the size
    seen (~16 units -> 26), cyan, glowing, with the cyan spark at its centre"""
    R = 24
    x0, y0 = int(STAR[0]) - R, int(STAR[1]) - R
    a = np.asarray(im).astype(float)
    xs = np.arange(x0, x0 + 2 * R)
    online = np.abs(xs - NOW_X) < 3.5
    yy, xx = np.mgrid[0:2 * R, 0:2 * R] - R
    w = np.clip((R - np.hypot(xx, yy)) / 4, 0, 1)
    reg = a[y0:y0 + 2 * R, x0:x0 + 2 * R]
    reg[:, ~online] *= (1 - w[:, ~online])[..., None]
    lum = Image.open(STAR_SRC).convert('L').point(lambda v: max(0, v - 63) * 255 // 192)
    px = int(round(16 * 1.6 * 1.5))
    st = np.asarray(lum.resize((px, px), Image.LANCZOS).rotate(17, resample=Image.BICUBIC)).astype(float) / 255
    glow = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5))).astype(float) / 255
    layer = np.zeros((px, px, 3))
    for i, (c, g) in enumerate(zip((200, 255, 255), (0, 200, 255))):
        layer[..., i] = 1.5 * c * st + 1.6 * g * glow
    out = add_layer(Image.fromarray(a.astype(np.uint8)), layer, (NOW_X, STAR[1]))
    return add_layer(out, ball(40, (255, 255, 255), (60, 220, 255), 5.0, 8.0), (NOW_X, STAR[1]))


def zoom(im, box, k):
    c = im.crop(box)
    return c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)


def pair(a, b, la, lb, gap=8):
    out = Image.new('RGB', (a.width + b.width + gap, max(a.height, b.height)), (255, 0, 255))
    out.paste(label(a, la), (0, 0))
    out.paste(label(b, lb), (a.width + gap, 0))
    return out


def main():
    rows = []
    # A
    f180 = frame(180)
    g = fix_glow(f180)
    rows.append(label(f180.crop((0, 20, 2560, 150)), 'A ours t180: the glow brightest at its right end, sliced at px 2240 (16:9 edge), the line runs on'))
    rows.append(label(g.crop((0, 20, 2560, 150)), 'A mock: turned like WoR (brightest past the now line), across the full line, fading out at the screen edge'))
    if WOR_MIC:
        w = Image.open(os.path.join(WOR_MIC, 'm046.png')).convert('RGB').crop((0, 460, 1280, 530))
        rows.append(label(w.resize((2560, 140), Image.LANCZOS), 'A WoR (720p video, m046): brightest after the now line, fading right'))
    # B
    s = fix_streak(f180)
    zs = [zoom(f180, (int(x) - 50, int(y) - 50, int(x) + 50, int(y) + 50), 4) for x, y in STREAK]
    zm = [zoom(s, (int(x) - 50, int(y) - 50, int(x) + 50, int(y) + 50), 4) for x, y in STREAK]
    rb = Image.new('RGB', (3 * 408 + 16, 2 * 408 + 8), (255, 0, 255))
    for i in range(3):
        rb.paste(label(zs[i], f'B ours, highway {i + 1}: +7.1 deg'), (i * 408, 0))
        rb.paste(label(zm[i], f'B mock: upright'), (i * 408, 408))
    if WOR_BAND:
        wb = Image.open(os.path.join(WOR_BAND, 'b020.png')).convert('RGB')
        rw = Image.new('RGB', (2 * 408, 408), (255, 0, 255))
        for i, cx in enumerate((566, 1172)):
            rw.paste(label(zoom(wb, (cx - 50, 712 - 50, cx + 50, 712 + 50), 4), f'WoR band {i + 1}'), (i * 408, 0))
        rows.append(pair(rb, rw, '', ''))
    else:
        rows.append(rb)
    # C
    clean = frame(176)
    f185 = frame(185)
    c185 = fix_ball(f185, clean)
    box = (870, 115, 1010, 225)
    zc = [label(zoom(f185, box, 4), 'C ours t185: 9 units right of the line, orange'),
          label(zoom(c185, box, 4), 'C mock: on the line, 0.75x, WoR yellow')]
    if WOR_MIC:
        zc.append(label(zoom(Image.open(os.path.join(WOR_MIC, 'm033.png')).convert('RGB'), (360, 495, 453, 568), 6),
                        'C WoR m033'))
    # D
    f184 = frame(184)
    d184 = fix_star(f184, clean)
    zc += [label(zoom(f184, box, 4), 'D ours t184: star ~16 units'), label(zoom(d184, box, 4), 'D mock: star 1.6x, on the line (spark as now)')]
    w = sum(z.width for z in zc) + 8 * (len(zc) - 1)
    rc = Image.new('RGB', (w, max(z.height for z in zc)), (255, 0, 255))
    x = 0
    for z in zc:
        rc.paste(z, (x, 0))
        x += z.width + 8
    rows.append(rc)
    W = 2560
    fitted = [r if r.width == W else r.resize((W, int(r.height * W / r.width)), Image.LANCZOS) for r in rows]
    sheet = Image.new('RGB', (W, sum(r.height + 10 for r in fitted)), (255, 0, 255))
    y = 0
    for r in fitted:
        sheet.paste(r, (0, y))
        y += r.height + 10
    sheet.save(OUT)
    print(OUT, sheet.size)


if __name__ == '__main__':
    main()
