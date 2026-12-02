"""Mocks for the WoR footage check (user 2026-12-02: "check how it is done in WOR ... do a complete full double check on
all elements ... specially in vocals and highway sizing and placement"; "Mock all four"). Our frames (2560x1080) are
cropped to the central 16:9 and scaled to the footage's 720p (1 canvas unit = 1 px), next to WoR's
(WOR Full Band.mp4 / WOR_microphone_gameplay.mp4 frames; the microphone video has 7 px black side bars).

  A  the lyric band: WoR's near-black band (0.92) under the lyrics, edge to edge, hard bottom edge
     (3g1v rows 169..200, 1v 600..628); ours the DE's 3-piece band (canvas 33..1194, 0.9). Our test venue is black,
     so both are shown over a venue (a WoR results-screen frame) with the highway's 0.65 black between the lines.
  B  the score group 13 px left in 3g1v (WoR's box at x 932, ours 945) and the rating star 0.9x (WoR 60 px tall,
     ours 67) on WoR's centre (3g1v 1137,264; 1v unchanged).
  C  the guitar highways on WoR's rails (y 690: WoR 48..426 / 453..831 / 858..1236, ours 51..419 / 456..824 /
     861..1229; WoR's converge less: ~10 % wider near the top), the strike line kept (y 645) and the top end at
     WoR's ~400 (ours 384; WoR's own top is half under the gamertags), then the side elements on WoR's places: the
     x4 circles 1.13x on (372.5, 470.4) / (777.8, 471.2) / (1183.9, 470.9) (ours 38 px at y 481), the rock meter
     tubes slid up their rail (+8.5, -18: WoR's green top 496, ours 514), the star power tubes (-4.5, -11: WoR's
     fill bottom 603, ours 614).

usage: python tools/mock_wor_check_v1.py <dir with WoR 720p frames + ours_*.png> <out dir>
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import cv2


def load(d, name):
    return np.asarray(Image.open(os.path.join(d, name)).convert('RGB')).astype(float)


def label_rows(rows, scale=1):
    """[(label, HxWx3 float)] -> one image, each with a label strip"""
    ims = []
    for lab, a in rows:
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        if scale != 1:
            im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
        c = Image.new('RGB', (im.width, im.height + 20), (70, 0, 0))
        c.paste(im, (0, 20))
        ImageDraw.Draw(c).text((5, 4), lab, fill=(255, 255, 255))
        ims.append(c)
    out = Image.new('RGB', (max(i.width for i in ims), sum(i.height for i in ims)))
    y = 0
    for i in ims:
        out.paste(i, (0, y))
        y += i.height
    return out


# ---- A: lyric band
def over_venue(o, venue, lines, band):
    """our HUD (over a black venue) composited over a venue: black pixels -> the venue, x 0.35 between the vocal
    lines (the highway's 0.65 black), x (1 - band alpha) under the lyric band. band = (y0, y1, x0, x1, alpha, soft)"""
    h, w = o.shape[:2]
    bg = o.max(2) <= 22                                         # near-black: our venue (and the highway's own dark)
    dim = np.ones((h, w))
    dim[lines[0] + 3:lines[1] - 1] = 0.35
    y0, y1, x0, x1, a, soft = band
    xs = np.arange(w)
    ramp = np.clip(np.minimum(xs - x0, x1 - xs) / soft, 0, 1) if soft else ((xs >= x0) & (xs < x1)).astype(float)
    dim[y0:y1] *= 1 - a * ramp[None, :]
    v = venue * dim[..., None]
    return np.where(bg[..., None], v + o, o)


def sheet_a(d):
    ven = np.asarray(Image.open(os.path.join(d, 'band_300.png')).convert('RGB').crop((0, 0, 1280, 240))
                     .filter(ImageFilter.GaussianBlur(1.5))).astype(float)[:, ::-1]   # its bright side at the right end
    rows = []
    # 3g1v: rows 0..230, lines 66 / 167
    w = load(d, 'band_90.png')[0:230]
    o = load(d, 'ours_3g1v_165.png')[0:230]
    v = np.asarray(Image.fromarray(ven.astype(np.uint8)).resize((1280, 230))).astype(float)
    rows += [('WoR band 90 s: a near-black band under the lyrics, edge to edge, hard bottom edge (rows 169..200)', w),
             ('ours now (3g1v t165, over a venue): the DE band, canvas 33..1194, 0.9, soft ends, rows 172..204',
              over_venue(o, v, (66, 167), (172, 204, 33, 1194, 0.9, 22))),
             ('MOCK: WoR band, rows 169..200, 0.92, full width (to the screen edges on ultrawide), hard edges',
              over_venue(o, v, (66, 167), (169, 201, 0, 1280, 0.92, 0)))]
    # 1v: rows 470..660, lines 496 / 597
    w = load(d, 'mic_100.png')[470:660]
    o = load(d, 'ours_1v_150.png')[470:660]
    v = np.asarray(Image.fromarray(ven.astype(np.uint8)).resize((1280, 190))).astype(float)
    rows += [('WoR mic 100 s (7 px side bars in this video): the same band, rows 600..628', w),
             ('ours now (1v t150, star power on, over a venue): DE band rows 600..632, canvas 33..1194',
              over_venue(o, v, (26, 127), (130, 162, 33, 1194, 0.9, 22))),
             ('MOCK: rows 600..628, 0.92, full width, hard edges',
              over_venue(o, v, (26, 127), (130, 159, 0, 1280, 0.92, 0)))]
    # the right end, 3x (3g1v): where the DE band stops (1194) and WoR's runs on
    o = load(d, 'ours_3g1v_165.png')[150:225]
    v = np.asarray(Image.fromarray(ven.astype(np.uint8)).resize((1280, 230))).astype(float)[150:225]
    w = load(d, 'band_90.png')[150:225]
    z = lambda a: a[:, 1080:1280]
    zoom = np.concatenate([z(w), np.zeros((75, 6, 3)), z(over_venue(o, v, (-200, 17), (22, 54, 33, 1194, 0.9, 22))),
                           np.zeros((75, 6, 3)), z(over_venue(o, v, (-200, 17), (19, 51, 0, 1280, 0.92, 0)))], 1)
    rows.append(('right end x 1080..1280, 3x: WoR | ours now (the DE band ends at 1194) | MOCK', zoom))
    return _with_zoom(rows)


def _with_zoom(rows):
    top = label_rows(rows[:6])
    zl = rows[6]
    z = label_rows([zl], 3)
    out = Image.new('RGB', (max(top.width, z.width), top.height + z.height))
    out.paste(top, (0, 0))
    out.paste(z, (0, top.height))
    return out


# ---- B: score group and star
def star_layer(o, cx, cy):
    """the rating star (gold outline, its dark inside, its glow) as an RGBA layer, and its mask"""
    h, w = o.shape[:2]
    win = (slice(int(cy) - 60, int(cy) + 60), slice(int(cx) - 60, int(cx) + 60))
    r = o[win]
    gold = (r[..., 0] > 150) & (r[..., 1] > 120) & (r[..., 2] < 90)
    lab, n = ndimage.label(gold)
    k = np.argmax(ndimage.sum(gold, lab, range(1, n + 1))) + 1
    m = ndimage.binary_fill_holes(ndimage.binary_closing(lab == k, iterations=3))
    # + the glow: yellow pixels around it only (not the white score digits or the box's grey rim)
    yel = (r[..., 0] > 60) & (r[..., 1] > 0.55 * r[..., 0]) & (r[..., 2] < 0.45 * r[..., 0])
    m = m | (ndimage.binary_dilation(m, iterations=10) & yel)
    full = np.zeros((h, w), bool)
    full[win] = m
    return full


def rescale_star(o, cx, cy, k, nx, ny, box_end):
    h, w = o.shape[:2]
    m = star_layer(o, cx, cy)
    a = ndimage.gaussian_filter(m.astype(float), 1.2)
    layer = o.copy()
    out = o.copy()
    # erase: the box goes on under the star up to box_end (its column just left of the star), the rest black
    for y in np.nonzero(m.any(1))[0]:
        xs = np.nonzero(m[y])[0]
        src = o[y, xs.min() - 3]
        for x in xs:
            if o[y, x].min() > 110:                              # the white score digits stay
                continue
            out[y, x] = src if (src.max() > 25 and x <= box_end) else 0.0
    # scale the layer about (cx, cy) and put its centre on (nx, ny)
    M = np.float32([[k, 0, nx - k * cx], [0, k, ny - k * cy]])
    L = cv2.warpAffine(layer.astype(np.float32), M, (w, h), flags=cv2.INTER_LINEAR)
    A = cv2.warpAffine(a.astype(np.float32), M, (w, h), flags=cv2.INTER_LINEAR)[..., None]
    return out * (1 - A) + L * A


def shift_region(o, box, dx):
    x0, y0, x1, y1 = box
    out = o.copy()
    reg = o[y0:y1, x0:x1].copy()
    out[y0:y1, x0:x1] = 0.0
    out[y0:y1, x0 + dx:x1 + dx] = np.maximum(out[y0:y1, x0 + dx:x1 + dx], reg)
    return out


def sheet_b(d):
    rows = []
    box3 = (850, 215, 1210, 325)
    w = load(d, 'band_120.png')
    o = load(d, 'ours_3g1v_150.png')
    m = shift_region(o, box3, -13)
    m = rescale_star(m, 1153.1 - 13, 265.6, 0.9, 1137.0, 264.0, 1125)
    crop = lambda a: a[205:330, 840:1215]
    rows += [('WoR band 120 s (3g1v): box left edge 932, star 60 px tall, centre 1137,264', crop(w)),
             ('ours now (3g1v t150): box 945 (13 px right), star 67 px, centre 1153,266', crop(o)),
             ('MOCK: the whole group 13 px left, the star 0.9x on WoR centre', crop(m))]
    w = load(d, 'mic_100.png')
    o = load(d, 'ours_1v_120.png')
    m = rescale_star(o, 1095.4, 439.8, 0.9, 1095.4, 439.8, 1083)
    crop = lambda a: a[385:495, 840:1215]
    rows += [('WoR mic 100 s (1v; 7 px side bars, x scaled 0.989): star ~60 px', crop(w)),
             ('ours now (1v t120): star 67 px', crop(o)),
             ('MOCK: the star 0.9x, same centre (the 1v group is already in place)', crop(m))]
    return label_rows(rows, 2)


# ---- C: highways and their side elements
SLOPE = 0.383                                                   # our rails: x per row (both sides)
OURS_L690, OURS_R690 = (51.5, 456.5, 861.5), (418.5, 823.5, 1228.5)
WOR_L690, WOR_R690 = (48.5, 453.5, 858.5), (426.0, 831.0, 1235.5)
WOR_SLOPE_L, WOR_SLOPE_R = 0.367, 0.383
OURS_TOP, WOR_TOP, STRIKE = 384.0, 400.0, 645.0
CIRCLE_OURS = ((366.4, 481.0), (770.9, 481.0), (1176.4, 481.0))
CIRCLE_WOR = ((372.5, 470.4), (777.8, 471.2), (1183.9, 470.9))
CIRCLE_K = 43.0 / 38.0
ROCK_D, SP_D = (8.5, -18.0), (-4.5, -11.0)


def rails_ours(i, y):
    return OURS_L690[i] + (690 - y) * SLOPE, OURS_R690[i] - (690 - y) * SLOPE


def rails_wor(i, y):
    return WOR_L690[i] + (690 - y) * WOR_SLOPE_L, WOR_R690[i] - (690 - y) * WOR_SLOPE_R


def element_masks(o, i):
    """the rock meter tube (left of the left rail), the x4 circle and the star power tube (right of the right rail)"""
    h, w = o.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    l, r = rails_ours(i, ys)
    lit = o.max(2) > 14
    band = (ys >= 430) & (ys < 650)
    rock = band & lit & (xs < l - 3.5) & (xs > l - 45)        # 3.5 px off the rail line: the rail itself stays
    right = band & lit & (xs > r + 3.5) & (xs < r + 75)
    circle = right & (np.hypot(xs - CIRCLE_OURS[i][0], ys - CIRCLE_OURS[i][1]) < 26)
    sp = right & ~circle & (ys >= 500)
    return rock, circle, sp


def paste(dst, src, mask, M):
    h, w = dst.shape[:2]
    L = cv2.warpAffine((src * mask[..., None]).astype(np.float32), M, (w, h), flags=cv2.INTER_LINEAR)
    A = cv2.warpAffine(mask.astype(np.float32), M, (w, h), flags=cv2.INTER_LINEAR)[..., None]
    return dst * (1 - np.clip(A, 0, 1)) + L          # L is premultiplied by the mask


def sheet_c(d):
    w = load(d, 'band_30.png')
    o = load(d, 'ours_3g1v_120.png')
    h, W = o.shape[:2]
    clean = o.copy()
    masks = [element_masks(o, i) for i in range(3)]
    for ms in masks:
        for mk in ms:
            clean[mk] = 0.0
    # each highway re-projected onto WoR's rails: its strike line and top end corners onto WoR's
    out = clean.copy()
    out[370:] = 0.0
    for i in range(3):
        src = np.float32([[rails_ours(i, STRIKE)[0], STRIKE], [rails_ours(i, STRIKE)[1], STRIKE],
                          [rails_ours(i, OURS_TOP)[0], OURS_TOP], [rails_ours(i, OURS_TOP)[1], OURS_TOP]])
        dst = np.float32([[rails_wor(i, STRIKE)[0], STRIKE], [rails_wor(i, STRIKE)[1], STRIKE],
                          [rails_wor(i, WOR_TOP)[0], WOR_TOP], [rails_wor(i, WOR_TOP)[1], WOR_TOP]])
        H = cv2.getPerspectiveTransform(src, dst)
        warped = cv2.warpPerspective(clean.astype(np.float32), H, (W, h), flags=cv2.INTER_LINEAR)
        x0 = 0 if i == 0 else int((WOR_R690[i - 1] + WOR_L690[i]) / 2)
        x1 = W if i == 2 else int((WOR_R690[i] + WOR_L690[i + 1]) / 2)
        out[370:, x0:x1] = warped[370:, x0:x1]
    for i, (rock, circle, sp) in enumerate(masks):
        out = paste(out, o, rock.astype(float), np.float32([[1, 0, ROCK_D[0]], [0, 1, ROCK_D[1]]]))
        out = paste(out, o, sp.astype(float), np.float32([[1, 0, SP_D[0]], [0, 1, SP_D[1]]]))
        (cx, cy), (nx, ny) = CIRCLE_OURS[i], CIRCLE_WOR[i]
        out = paste(out, o, circle.astype(float),
                    np.float32([[CIRCLE_K, 0, nx - CIRCLE_K * cx], [0, CIRCLE_K, ny - CIRCLE_K * cy]]))
    crop = lambda a: a[370:720]
    rows = [('WoR band 30 s: rails at y 690 48..426 / 453..831 / 858..1236, x4 circles centred y 470 (43 px), '
             'rock meter green top 496', crop(w)),
            ('ours now (3g1v t120): rails 51..419 / 456..824 / 861..1229 (2.7 % narrower, ~10 % near the top), '
             'circles y 481 (38 px), green top 514', crop(o)),
            ('MOCK: each highway on WoR rails (strike line kept, top at ~400), circles 1.13x on WoR centres, '
             'tubes slid up their rails', crop(out))]
    return label_rows(rows)


def main(d, out):
    os.makedirs(out, exist_ok=True)
    for tag, fn in (('a_lyric_band', sheet_a), ('b_score_star', sheet_b), ('c_highways', sheet_c)):
        p = os.path.join(out, f'mock_wor_check_v1_{tag}.png')
        fn(d).save(p)
        print('wrote', p)


if __name__ == '__main__':
    main(*sys.argv[1:3])
