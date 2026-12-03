"""Mock v3 of the vocal HUD against WoR's full-band footage (user 2026-11-29: "take into account the WOR full band
gameplay I recently provided you to remock, it needs to be as accurate as possible").

v2 (mock_vocal_wor_v2) covered lines, notes, spoken words and star power. v3 audits every vocal element against the same
footage (C:\\Users\\rockb\\OneDrive\\Videos\\GH\\WOR Full Band.mp4, 720p = 1 px a unit, temporal medians) and redraws the
real 2.11 run frames with every difference fixed, then measures WoR, 2.11 and the mock the same way:

  1. lines       rail profile fitted as a whole (bright line, groove, second line): top 3.1 down, bottom 2.1 down; the
                 stroke is WoR's own texture at WoR's thickness (fit scale 0.95..1.0): unchanged
  2. panel       the whole meter panel (box, lamps, xN, phrase box, SP tube) 3.9 down, 1.0 right (2D fit on its edges)
  3. dividers    the two grey bars between the panel's boxes are dark in WoR (~5 against our ~65)
  4. arrowheads  WoR's are ~6 wide x 7 tall (ours ~9.5 x 14), with a dark rim over the line on their base side
  5. now line    WoR's green glow is one-sided: it trails ~20 units left (behind) and ~6 right; ours is symmetric
  6. notes       as v2 (edges 9.3 apart, golden, WoR's cross-section; ends: as WoR or kept thin)
  7. sung fill   golden 253,232,10 with warm edges (your rule: the fill is the notes' own colour, so it follows item 6)
  8. phrase bars the vertical phrase-end bars: same width (6..7), dimmer (45 against our 69)
  9. spoken      as v2      10. star power: as v2 (lines / panel / arrowheads as above)
Checked and matching (no change): lyrics (rows, size, colours), the strip's dimming (65 %), the lyric band (~90 %).

usage: python tools/mock_vocal_wor_v3.py [run folder] [cache folder with wfb_all.npy]
Out: docs/mocks/mock_vocal_wor_v3.png
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage, optimize

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
HERE = _TOOLS
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
RUN = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, 'tests', 'results', 'band-20261126-015039')
SCR = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(ROOT, 'tests', 'results', '_wor_cache')
sys.argv = [sys.argv[0], RUN, SCR]
import mock_vocal_wor_v2 as v2  # noqa: E402
from mock_vocal_wor_v2 import U, X0, TOP_Y, BOT_Y, m2, m3, wv  # noqa: E402

OUT = os.path.join(ROOT, 'docs', 'mocks', 'mock_vocal_wor_v3.png')
LINE_DY = (3.1, 2.1)                      # top, bottom (fit of the whole rail profile)
PANEL_D = (0.9, 4.0)                      # dx, dy of the meter panel
PANEL_X = (137.0, 385.5)                  # the panel block (ours, units); the top line inside it moves with it
PANEL_Y = (18.0, 72.0)
DIVIDERS = ((235.4, 239.6), (278.7, 282.6))   # ours, units (x), y 28..58
DIV_Y = (28.0, 58.0)
DIV_K = 0.08                              # WoR: ~5 against our ~65
NOW_X = 406.0
ARROW_WH = (6.0, 7.0)                     # WoR's white part, 50 % extents (units)
ARROW_BASE = (67.0, 167.6)                # WoR: the top arrow's white starts at 67.0, the bottom one's ends at 167.6
RIM = dict(w=7.0, out=2.6, inn=0.8, a=0.85)   # the dark rim on the base side (over the line)
BAR_K = 45.5 / 69.0                       # phrase-end bars
SP_SETS_OURS = (106, 108, 110, 112, 134, 136, 138, 140, 162, 164, 166, 168)
DQ = np.arange(-26, 24.01, 0.5)           # the now line's glow, units from its centre


def ours(t):
    return v2.ours(t)


def have(t):
    return os.path.exists(os.path.join(RUN, f'3g1v_t{t:03d}.png'))


def cv(a):
    """canvas crop of a full frame (420 x 1920 px)"""
    return a[:420, X0:X0 + 1920]


def video(c):
    """our canvas crop at the video's scale (1 px a unit, box filter)"""
    return np.asarray(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize((1280, 280), Image.BOX)).astype(float)


# ------------------------------------------------------------------------------------------------------- measurements
def rail_fit(prof_full, target, yc, lo, hi):
    """shift (units) that best maps a full-res (1.5 px a unit) line profile onto the video's rows lo..hi"""
    Of = prof_full.mean(1)
    yo = (np.arange(len(Of)) + 0.5) / U
    fine = np.arange(lo - 2, hi + 2, 0.05)
    t = target[lo:hi].mean(1)
    rows = np.arange(lo, hi)

    def model(q):
        d, g, b = q
        src = np.interp(fine - d, yo, Of, left=0, right=0)
        v = np.array([src[(fine >= r) & (fine < r + 1)].mean() for r in rows])
        return g * v + b
    best = None
    for d0 in np.arange(-5, 5.01, 0.5):
        r = optimize.least_squares(lambda q: model(q) - t, [d0, 1.0, 0.0], bounds=([-6, 0.3, -60], [6, 3, 60]))
        if best is None or r.cost < best.cost:
            best = r
    return float(best.x[0]), float(np.sqrt((best.fun ** 2).mean()))


def col_median_profile(frames, s, x0u, x1u):
    return np.median(np.stack([np.median(f[:, int(x0u * s):int(x1u * s)], axis=1) for f in frames]), 0)


def panel_offset(Wmed, Cmed):
    """(dx, dy) that moves a canvas median (1.5 px a unit) onto WoR's median panel (edge maps, 26..62 x 132..392)"""
    Ge = np.hypot(ndimage.sobel(Wmed.mean(2), 0), ndimage.sobel(Wmed.mean(2), 1))
    Go = ndimage.gaussian_filter(np.hypot(ndimage.sobel(Cmed.mean(2), 0), ndimage.sobel(Cmed.mean(2), 1)), 1.0)
    Y, X = np.mgrid[26:62, 132:392] + 0.5
    T = ndimage.gaussian_filter(Ge, 0.67)[26:62, 132:392]
    T = (T - T.mean()) / T.std()

    def cost(p):
        w = ndimage.map_coordinates(Go, [(Y - p[1]) * U - 0.5, (X - p[0]) * U - 0.5], order=1)
        return -(((w - w.mean()) / w.std()) * T).mean()
    best = min(((cost([dx, dy]), dx, dy) for dy in np.arange(-2, 6, 0.5) for dx in np.arange(-3, 3, 0.5)))
    r = optimize.minimize(cost, [best[1], best[2]], method='Nelder-Mead', options=dict(xatol=0.02, fatol=1e-5))
    return float(r.x[0]), float(r.x[1])


def arrow_extent(V):
    """the arrowheads' white parts on a video-scale median (min RGB): (top start, top tip, top width, bottom tip,
    bottom end, bottom width), 50 % of the peak, sub-pixel"""
    L = V[..., :3].min(2)

    def cross(col, i0, step, thr):
        i = i0
        while 0 < i < len(col) - 1 and col[i] >= thr:
            i += step
        a, b = col[i - step], col[i]
        return (i - step) + step * float(np.clip((a - thr) / max(1e-6, a - b), 0, 1)) + 0.5

    def width(row, thr):
        """equivalent width: the row's area over its peak (x 398..414, the darkest end as the floor)"""
        seg = row[398:415].astype(float)
        bg = min(seg[:3].mean(), seg[-3:].mean())
        p = seg.max() - bg
        return float(np.clip((seg - bg) / max(1.0, p), 0, 1).sum())
    out = []
    col = L[:, 405:407].mean(1)
    seg = col[64:84]
    i = 64 + int(np.argmax(seg))
    thr = col[i] / 2
    out += [cross(col, i, -1, thr), cross(col, i, 1, thr)]
    wr = int(round(out[0] + 1.5))
    out.append(width(L[wr], max(1.0, L[wr, 400:412].max() / 2)))
    seg = col[146:166]
    i = 146 + int(np.argmax(seg))
    thr = col[i] / 2
    out += [cross(col, i, -1, thr), cross(col, i, 1, thr)]
    wr = int(round(out[4] - 2.0))
    out.append(width(L[wr], L[wr, 400:412].max() / 2))
    return out


def quiet(frames, s):
    """frames with nothing sung at the now line (no yellow in x 370..404 between the lines)"""
    keep = []
    for f in frames:
        c = f[int(72 * s):int(160 * s), int(370 * s):int(404 * s)]
        y = (c[..., 0] > 150) & (c[..., 1] > 120) & (c[..., 2] < 100)
        if y.sum() < 5 * s * s:
            keep.append(f)
    return keep


def glow_profile(frames, s, rows=(84, 146)):
    """the now line's glow (RGB over the far background) by distance from x 406 (DQ units), median over frames"""
    P = []
    for f in frames:
        band = f[int(rows[0] * s):int(rows[1] * s)].astype(float).mean(0)            # x by 3
        xx = (np.arange(band.shape[0]) + 0.5) / s
        far = band[int(440 * s):int(480 * s)].mean(0)
        P.append(np.stack([np.interp(NOW_X + DQ, xx, band[:, k]) for k in range(3)], 1) - far)
    return np.median(P, 0)


def fill_profile(frames, s, xs=(380, 398)):
    """median vertical (R, G, B) profile of the sung fill just behind the now line, centred on its yellow core"""
    Qf = np.arange(-16, 16.01, 0.5)
    out = []
    for a in frames:
        c = a[:, int(xs[0] * s):int(xs[1] * s)].astype(float).mean(1)
        y0, y1 = int(75 * s), int(158 * s)
        yel = (c[y0:y1, 0] > 200) & (c[y0:y1, 1] > 180) & (c[y0:y1, 2] < 150)
        if yel.sum() < 4 * s:
            continue
        rows = np.where(yel)[0]
        if rows.max() - rows.min() > 30 * s:
            continue
        cy = (y0 + (rows.min() + rows.max() + 1) / 2) / s
        yy = (np.arange(a.shape[0]) + 0.5) / s
        p = np.stack([np.interp(cy + Qf, yy, c[:, k]) for k in range(3)], 1)
        if p[:4].mean() > 50 or p[-4:].mean() > 50:
            continue
        out.append(p)
    return (np.median(out, 0) if out else np.zeros((len(Qf), 3))), len(out), Qf


def phrase_bars(frames, s):
    """brightness of the vertical phrase-end bars over their background (rows 85..150), and their width"""
    vals, wid = [], []
    for f in frames:
        a = f[int(85 * s):int(150 * s)].astype(float)
        lum, sat = a.mean(2), a.max(2) - a.min(2)
        lo, hi = np.percentile(lum, 20, axis=0), np.percentile(lum, 80, axis=0)
        x, n = int(430 * s), lum.shape[1]
        g = int(round(3 * s))
        while x < n - int(16 * s):
            if lo[x] > 25 and hi[x] - lo[x] < 25 and np.median(sat[:, x]) < 25:
                e = x
                while e < n - 1 and lo[e] > 0.5 * lo[x]:
                    e += 1
                w = (e - x) / s
                if 4 <= w <= 10 and lo[x - g] < lo[x] * 0.4 and lo[min(n - 1, e + g)] < lo[x] * 0.4:
                    vals.append(np.median(lo[x + 1:e - 1]) - (lo[x - g] + lo[min(n - 1, e + g)]) / 2)
                    wid.append(w)
                x = e + 1
            else:
                x += 1
    return (float(np.median(vals)) if vals else float('nan')), (float(np.median(wid)) if wid else float('nan')), len(vals)


# ------------------------------------------------------------------------------------------------------------- edits
def line_P(a):
    """our two line profiles (rows r0..r1 px, RGB) from clean columns, as v2.shift_lines"""
    cols = np.r_[X0 + int(430 * U):X0 + int(790 * U), X0 + int(830 * U):X0 + int(1200 * U)]
    out = []
    for ypx in (TOP_Y * U, BOT_Y * U):
        r0, r1 = int(ypx) - 10, int(ypx) + 22
        P = np.median(a[r0:r1][:, cols], axis=1)
        out.append((r0, r1, np.where(P > 2, P, 0)))
    return out


def shift_lines(a, Ps, dys=LINE_DY):
    """both lines moved down across the whole width (sub-pixel): each line's profile taken out and put back shifted"""
    a = a.copy()
    for (r0, r1, P), du in zip(Ps, dys):
        d = du * U
        a[r0:r1] = np.clip(a[r0:r1] - P[:, None, :], 0, 255)
        rows = np.arange(r0, r1)
        sh = np.stack([np.interp(rows - d, rows, P[:, c], left=0, right=0) for c in range(3)], 1)
        a[r0:r1] += sh[:, None, :]
    return a.clip(0, 255)


def erase_arrows(a, Ps):
    """our arrowheads taken out: each pixel of their box rebuilt from the line's profile and the now line's own columns
    a little beyond the tip"""
    a = a.copy()
    xa, xb = X0 + int(398 * U), X0 + int(415 * U)
    (t0, t1, Pt), (b0, b1, Pb) = Ps
    for (ya, yb), ref, (r0, r1, P) in (((63.0, 82.0), 85.0, (t0, t1, Pt)), ((144.0, 164.5), 141.0, (b0, b1, Pb))):
        ra, rb = int(ya * U), int(yb * U)
        now = a[int(ref * U), xa:xb]
        stop = (TOP_Y + LINE_DY[0] - 1.0) * U if ref > ya else None     # the now line ends under the moved top line
        for r in range(ra, rb):
            line = P[r - r0] if r0 <= r < r1 else np.zeros(3)
            a[r, xa:xb] = line[None, :] if (stop is not None and r < stop) else np.maximum(line[None, :], now)
    return a


def dark_dividers(a):
    a = a.copy()
    ya, yb = int(DIV_Y[0] * U), int(DIV_Y[1] * U)
    for x0, x1 in DIVIDERS:
        xa, xb = X0 + int(np.floor(x0 * U)), X0 + int(np.ceil(x1 * U))
        blk = a[ya:yb, xa:xb]
        grey = (blk.max(2) - blk.min(2) < 14) & (blk.mean(2) > 25)
        blk[grey] *= DIV_K
    return a


def move_panel(dst, src):
    """the panel block of `src` (ours, unshifted) drawn into `dst` moved PANEL_D (bilinear)"""
    dx, dy = PANEL_D
    xa, xb = X0 + int(PANEL_X[0] * U), X0 + int(PANEL_X[1] * U)
    ya, yb = int(PANEL_Y[0] * U), int((PANEL_Y[1] + dy) * U)
    Y, X = np.mgrid[ya:yb, xa:xb].astype(float)
    for c in range(3):
        dst[ya:yb, xa:xb, c] = ndimage.map_coordinates(src[..., c], [Y - dy * U, X - dx * U], order=1)
    return dst


def fix_glow(a, delta):
    """the now line's glow made WoR's (one-sided): delta (DQ x RGB) added between the lines, outside the core"""
    a = a.copy()
    ya, yb = int((TOP_Y + LINE_DY[0] - 1.0) * U), int((BOT_Y - 3) * U)
    xs = X0 + np.arange(int((NOW_X + DQ[0]) * U), int((NOW_X + DQ[-1]) * U))
    du = (xs - X0 + 0.5) / U - NOW_X
    w = np.clip((np.abs(du) - 1.0) / 1.0, 0, 1)
    add = np.stack([np.interp(du, DQ, delta[:, k]) for k in range(3)], 1) * w[:, None]
    a[ya:yb, xs[0]:xs[-1] + 1] = np.clip(a[ya:yb, xs[0]:xs[-1] + 1] + add[None], 0, 255)
    return a


def recolour_fill(a, fmap):
    """the sung fill (the yellow inside the strip that is not an unsung outline) recoloured by brightness: our pale
    yellow profile -> WoR's golden one (white cores stay)"""
    a = a.copy()
    ya, yb = int((TOP_Y + 6) * U), int((BOT_Y - 3) * U)
    c = a[ya:yb]
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    m = (r > 40) & (g > 40) & (b < 0.45 * g) & (np.abs(r - g) < 0.22 * g + 8)
    lum = (r + g) / 2
    bo, rgb_w = fmap
    new = np.stack([np.interp(lum, bo, rgb_w[:, k]) for k in range(3)], -1)
    c[m] = new[m]
    a[ya:yb] = c
    return a


def dim_bars(a, sat_max=8):
    """the vertical phrase-end bars (flat grey columns between the lines) dimmed to WoR's"""
    a = a.copy()
    ya, yb = int((TOP_Y + 8) * U), int((BOT_Y - 4) * U)
    c = a[ya:yb, X0 + int(420 * U):X0 + 1920]
    lum, sat = c.mean(2), c.max(2) - c.min(2)
    grey = (sat < sat_max) & (lum > 40) & (lum < 90)
    cols = np.where(grey.mean(0) > 0.6)[0]
    if len(cols):
        cols = np.unique(np.clip(np.concatenate([cols - 1, cols, cols + 1]), 0, c.shape[1] - 1))
        sub = c[:, cols]
        g = (sub.max(2) - sub.min(2) < sat_max + 2) & (sub.mean(2) > 8)
        sub[g] *= BAR_K
        c[:, cols] = sub
    return a


def arrow_tex():
    """our spike texture (down) as floats, and its white part's box (texels)"""
    im = np.asarray(wv._spike_211('down')).astype(float) / 255   # the 2.11 arrow this mock measured
    m = (im[..., 3] > 0.5) & (im[..., :3].mean(2) > 0.4)
    ys, xs = np.where(m)
    return im, (xs.min(), xs.max() + 1, ys.min(), ys.max() + 1)


ARROW_K = [1.0, 1.0]          # calibration of the white part's 50 % extents (set by calibrate_arrows)


def draw_arrows(a):
    """WoR-sized arrowheads (our texture) with a dark rim over the line on their base side"""
    im, (bx0, bx1, by0, by1) = arrow_tex()
    th, tw = im.shape[:2]
    kx = ARROW_WH[0] * ARROW_K[0] / (bx1 - bx0)
    ky = ARROW_WH[1] * ARROW_K[1] / (by1 - by0)
    W, H = tw * kx, th * ky                                               # units
    for name, base in (('down', ARROW_BASE[0]), ('up', ARROW_BASE[1])):
        tex = im if name == 'down' else im[::-1]
        # the rim: a dark bar over the line, base side, blurred
        layer = np.zeros(a.shape[:2])
        x0, x1 = (NOW_X - RIM['w'] / 2) * U, (NOW_X + RIM['w'] / 2) * U
        if name == 'down':
            y0, y1 = (base - RIM['out']) * U, (base + RIM['inn']) * U
        else:
            y0, y1 = (base - RIM['inn']) * U, (base + RIM['out']) * U
        layer[int(round(y0)):int(round(y1)), X0 + int(round(x0)):X0 + int(round(x1))] = RIM['a']
        layer = ndimage.gaussian_filter(layer, 0.45 * U)
        a = a * (1 - layer[..., None])
        # the white part's top (down) / bottom (up) on `base`
        if name == 'down':
            top = base - by0 * ky
        else:
            top = base - (th - by0) * ky
        cy = (top + H / 2) * U
        sx0 = X0 + (NOW_X - (bx0 + bx1) / 2 * kx) * U
        m3.blit(a, tex, sx0, W * U, cy, H * U)
    return a


# ------------------------------------------------------------------------------------------------------------ frames
class Kit:
    """everything a mock frame needs, measured once"""

    def __init__(self, W):
        self.W = W
        self.N = v2.notes_mock(W)
        ns = [i for i in range(40, 580) if not any(a <= i / 2 <= b for a, b in ((99, 111), (142, 154), (214, 232)))]
        self.ns = ns
        Wn = [np.asarray(W[i]) for i in ns]
        self.Wq = quiet(Wn, 1)
        self.ot = [t for t in range(90, 181) if have(t) and t not in SP_SETS_OURS]
        self.O = {t: ours(t) for t in self.ot}
        # frames whose rails are tinted (star power flashes like t090 / t138) are left out
        neutral = lambda a: abs(a[int(63 * U), X0 + 900, 0] - a[int(63 * U), X0 + 900, 2]) < 30  # noqa: E731
        self.ot = [t for t in self.ot if neutral(self.O[t])]
        self.O = {t: self.O[t] for t in self.ot}
        Oc = [cv(self.O[t]) for t in self.ot]
        self.Oq_t = [t for t, c in zip(self.ot, Oc) if quiet([c], 1.5)]
        gw = glow_profile(self.Wq, 1)
        go = glow_profile([cv(self.O[t]) for t in self.Oq_t], 1.5)
        self.gw, self.go = gw, go
        self.delta = gw - go
        fw, self.nfw, Qf = fill_profile(Wn, 1)
        fo, self.nfo, _ = fill_profile(Oc, 1.5)
        self.fw, self.fo, self.Qf = fw, fo, Qf
        # brightness map from the centre out (q >= 0): ours (R+G)/2 -> WoR RGB
        h = Qf >= 0
        bo = ((fo[h, 0] + fo[h, 1]) / 2)[::-1]
        rw = fw[h][::-1]
        kb, kr = [0.0], [np.zeros(3)]
        for v, c in zip(bo, rw):                    # edge -> centre; a plateau maps to its most central colour
            if v > kb[-1] + 0.5:
                kb.append(float(v))
                kr.append(c)
            else:
                kr[-1] = c
        self.fmap = (np.array(kb), np.array(kr))
        med = np.zeros_like(self.O[self.ot[0]])
        med[:420] = np.median([self.O[t][:420] for t in self.ot[::4]], 0)
        self.P_plain = line_P(med)                       # the rails of a plain frame (a median: no transient tint)

    def frame(self, t, ends='wor', notes=True):
        a = self.O[t] if t in self.O else ours(t)
        sp = [q for q in v2.sprites(a) if q[3][0] > m2.HW[0] + 1] if notes else []   # not the note under the now line
        c = m2.erase(a, [s[3] for s in sp]) if sp else a.copy()
        Ps = line_P(c)
        c = erase_arrows(c, Ps)
        c = recolour_fill(c, self.fmap)
        c = dim_bars(c)
        c = fix_glow(c, self.delta)
        src = dark_dividers(c)
        c = shift_lines(src, Ps)
        c = move_panel(c, src)
        c = draw_arrows(c)
        if sp:
            c = v2.redraw(c, sp, self.N['texf'][ends])
        return c

    def sp_frame(self, t, G):
        """star power: v2's blue fill and glows + this mock's lines, panel and arrowheads"""
        a = ours(t)
        c = a.copy()
        cc = cv(c)
        ymin, ymax = int(TOP_Y * U) + 6, int(BOT_Y * U) - 3
        # our blue fill (+41) down to WoR's (+9): only the blue a pixel has over its own R / G (greys, the lines and the
        # phrase bars keep their colour)
        k = wv.SP_BG_RGB[2] * wv.SP_BG_A - v2.SP_BLUE_KEEP
        blk = cc[ymin:ymax]
        ex = np.clip(blk[..., 2] - np.maximum(blk[..., 0], blk[..., 1]), 0, k)
        blk[..., 2] -= ex
        xg = int(390 * U)
        cc[:, xg:] = np.clip(cc[:, xg:] - v2.our_sp_glow_layer()[:, xg:], 0, 255)
        # the glow saturated the top line's G and B: the line put back from a plain frame (same sprite)
        r0, r1, Pn = self.P_plain[0]
        cols = np.r_[X0 + int(390 * U):X0 + int(398 * U), X0 + int(415 * U):X0 + 1920]
        c[r0:r1, cols] = Pn[:, None, :]
        Ps = self.P_plain
        c = erase_arrows(c, Ps)
        c = dim_bars(c, 20)
        src = dark_dividers(c)
        c = shift_lines(src, Ps)
        c = move_panel(c, src)
        c = draw_arrows(c)
        cc = cv(c)
        xs = (np.arange(1920) + 0.5) / U
        ys = (np.arange(420) + 0.5) / U
        top = np.stack([np.interp(ys, np.arange(280) + 0.5, G['Tv'][:, k], left=0, right=0) for k in range(3)], 1)
        top[(ys < 40) | (ys > 100)] = 0
        ex = np.interp(xs, np.arange(1280) + 0.5, G['Ex'])
        ex[xs < 388] = 0                                   # WoR's glow starts at the panel's edge (left: venue)
        cc += top[:, None, :] * ex[None, :, None]
        low = np.stack([np.interp(ys, np.arange(280) + 0.5, G['Lv'][:, k], left=0, right=0) for k in range(3)], 1)
        low[ys < 200] = 0
        cc += low[:, None, :] * np.interp(xs, np.arange(1280) + 0.5, G['El'])[None, :, None]
        c[:420, X0:X0 + 1920] = np.clip(cc, 0, 255)
        return c


def calibrate_arrows(kit, Wmed_v, iters=3):
    """scale the texture so the mock's arrowheads measure as WoR's (50 % extents at video scale)"""
    ew = arrow_extent(Wmed_v)
    tw = (ew[1] - ew[0], ew[2], ew[4] - ew[3], ew[5])
    base = np.zeros((420 + 20, 2560, 3))
    for _ in range(iters):
        frames = []
        for t in kit.ot[::6]:
            a = kit.O[t]
            Ps = line_P(a)
            c = erase_arrows(a, Ps)
            c = shift_lines(c, Ps)
            frames.append(cv(draw_arrows(c)))
        em = arrow_extent(video(np.median(frames, 0)))
        mh = ((em[1] - em[0]) + (em[4] - em[3])) / 2
        mw = (em[2] + em[5]) / 2
        ARROW_K[1] *= ((tw[0] + tw[2]) / 2) / mh
        ARROW_K[0] *= ((tw[1] + tw[3]) / 2) / mw
    del base
    return ew


# ------------------------------------------------------------------------------------------------------------- sheet
def lab(im, text, size=18):
    """a caption bar above the image (labels never cover it)"""
    from PIL import ImageDraw as D
    f = v2.lab_font(size)
    bar = Image.new('RGB', (im.width, size + 8), (24, 24, 24))
    D.Draw(bar).text((4, 3), text, fill=(255, 220, 90), font=f)
    out = Image.new('RGB', (im.width, im.height + bar.height), (24, 24, 24))
    out.paste(bar, (0, 0))
    out.paste(im, (0, bar.height))
    return out


def strip(a_canvas_video, y0=18, y1=216):
    return Image.fromarray(np.clip(a_canvas_video[y0:y1], 0, 255).astype(np.uint8))


def zoom(V, x0, y0, x1, y1, k):
    im = Image.fromarray(np.clip(V[y0:y1, x0:x1], 0, 255).astype(np.uint8))
    return im.resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS)


def zoom_ours(c, x0, y0, x1, y1, k):
    """from our full-res canvas crop (1.5 px a unit), k px a unit"""
    if c.shape[1] > 1920:
        c = cv(c)
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).crop((int(x0 * U), int(y0 * U), int(x1 * U), int(y1 * U)))
    return im.resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS)


def row3(ims, gap=6):
    w = sum(i.width for i in ims) + gap * (len(ims) - 1)
    h = max(i.height for i in ims)
    s = Image.new('RGB', (w, h), (24, 24, 24))
    x = 0
    for i in ims:
        s.paste(i, (x, 0))
        x += i.width + gap
    return s


def fit_w(im, w=1280):
    return im if im.width <= w else im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def main():
    W = v2.wor_all()
    kit = Kit(W)
    ns = kit.ns
    Wmed = np.median(np.stack([np.asarray(W[i]) for i in ns[::2]]).astype(np.float32), 0)
    ew = calibrate_arrows(kit, Wmed)
    print('arrow calibration', ARROW_K, 'WoR', np.round(ew, 2))

    mt = kit.ot
    M = {t: kit.frame(t) for t in mt}
    Mk = {t: kit.frame(t, 'kept') for t in (102,)}
    Oc = [cv(kit.O[t]) for t in mt]
    Mc = [cv(M[t]) for t in mt]
    Omed, Mmed = np.median(Oc, 0), np.median(Mc, 0)

    # ---- measures (WoR / 2.11 / mock, the same way)
    Wv = Wmed
    Wprof = np.median(np.stack([np.median(np.asarray(W[i])[:, 700:1270].astype(np.float32), axis=1) for i in ns[::2]]), 0)
    rows = []
    for nm, yc, lo, hi in (('top line', 63.0, 60, 72), ('bottom line', 165.0, 162, 173)):
        so, eo = rail_fit(col_median_profile(Oc, U, 700, 1270), Wprof, yc, lo, hi)
        sm, emm = rail_fit(col_median_profile(Mc, U, 700, 1270), Wprof, yc, lo, hi)
        rows.append((f'{nm}: offset to WoR (fit of the whole rail, units)', '0', f'{so:+.2f}', f'{sm:+.2f}'))
    po, pm = panel_offset(Wv, Omed), panel_offset(Wv, Mmed)
    rows.append(('panel: offset to WoR (dx, dy units)', '0, 0', f'{po[0]:+.1f}, {po[1]:+.1f}', f'{pm[0]:+.1f}, {pm[1]:+.1f}'))
    dv = lambda V: float(np.mean([V[40:55, int(x0) + 1:int(x1) + 1].mean() for x0, x1 in ((236, 240), (279, 283))]))  # noqa: E731
    Ov, Mv = video(Omed), video(Mmed)
    # dividers in WoR's place: ours at +1.0 on the mock
    dvo = float(np.mean([Omed[int(40 * U):int(55 * U), int(x0 * U):int(x1 * U)].mean() for x0, x1 in DIVIDERS]))
    dvm = float(np.mean([Mmed[int((40 + PANEL_D[1]) * U):int((55 + PANEL_D[1]) * U), int((x0 + PANEL_D[0]) * U):int((x1 + PANEL_D[0]) * U)].mean() for x0, x1 in DIVIDERS]))
    rows.append(('panel dividers (grey level)', f'{dv(Wv):.0f}', f'{dvo:.0f}', f'{dvm:.0f}'))
    eo = arrow_extent(Ov)
    emk = arrow_extent(Mv)
    f2 = lambda e: (f'top {e[1] - e[0]:.1f} tall x {e[2]:.1f} wide (from y {e[0]:.1f}); '  # noqa: E731
                    f'bottom {e[4] - e[3]:.1f} x {e[5]:.1f} (to y {e[4]:.1f})')
    rows.append(('arrowheads (white part, 50 %)', f2(ew), f2(eo), f2(emk)))
    gm = glow_profile([cv(M[t]) for t in kit.Oq_t], U)
    gq = lambda g, d: int(round(np.interp(d, DQ, g[:, 1])))  # noqa: E731
    ds = (-20, -12, -7, -4, 4, 7, 12)
    rows.append(('now line glow, G at ' + ', '.join(f'{d:+d}' for d in ds),
                 ', '.join(str(gq(kit.gw, d)) for d in ds), ', '.join(str(gq(kit.go, d)) for d in ds),
                 ', '.join(str(gq(gm, d)) for d in ds)))
    fm, nfm, Qf = fill_profile(Mc, U)
    cf = lambda p: tuple(int(v) for v in p[np.abs(Qf) <= 2].mean(0))  # noqa: E731
    ef = lambda p: tuple(int(v) for v in p[np.abs(np.abs(Qf) - 9) <= 0.5].mean(0))  # noqa: E731
    rows.append(('sung fill core / edge at 9 units (R,G,B)', f'{cf(kit.fw)} / {ef(kit.fw)}', f'{cf(kit.fo)} / {ef(kit.fo)}',
                 f'{cf(fm)} / {ef(fm)}'))
    bw = phrase_bars([np.asarray(W[i]) for i in ns], 1)
    bo = phrase_bars(Oc, U)
    bm = phrase_bars(Mc, U)
    rows.append(('phrase-end bars: grey over bg / width', f'{bw[0]:.0f} / {bw[1]:.1f}', f'{bo[0]:.0f} / {bo[1]:.1f}', f'{bm[0]:.0f} / {bm[1]:.1f}'))
    sel = np.abs(v2.Q) <= 10
    pr, _ = v2.note_profiles(Mc, U)
    rows.append(('notes: edge spacing / profile rmse vs WoR', f'{v2.peak_spacing(kit.N["wt"]):.2f} / 0',
                 f'{v2.peak_spacing(kit.N["po"]):.2f} / {np.sqrt(((kit.N["po"][sel] - kit.N["wt"][sel]) ** 2).mean()):.0f}',
                 f'{v2.peak_spacing(pr):.2f} / {np.sqrt(((pr[sel] - kit.N["wt"][sel]) ** 2).mean()):.0f}'))
    for r in rows:
        print(' | '.join(r))

    # ---- sheet
    parts = []
    head = v2.tile_text([
        'mock_vocal_wor_v3: every vocal element against WoR\'s full-band footage (WOR Full Band.mp4, 720p = 1 px a unit), drawn over the real 2.11 run',
        'WoR, 2.11 and the MOCK are measured the same way (temporal medians over the song); nothing is built yet'], size=20, bold_first=True)
    props = v2.tile_text([
        'PROPOSED (each is a constant or a texture in the build)',
        f'1. Lines: top {LINE_DY[0]} units lower, bottom {LINE_DY[1]} lower (fit of the whole rail: bright line, groove, second line). Their stroke already is WoR\'s texture at WoR\'s thickness.',
        f'2. Panel: the whole meter panel {PANEL_D[1]} units lower and {PANEL_D[0]} right (boxes, lamps, xN, phrase box and SP tube together).',
        '3. Panel dividers: the two grey bars between the boxes go dark, as WoR\'s.',
        f'4. Arrowheads: WoR\'s size (white part {(ew[1] - ew[0] + ew[4] - ew[3]) / 2:.1f} tall, {(ew[2] + ew[5]) / 2:.1f} wide at half brightness; ours 10..14 tall, 6..9.5 wide: see C), with WoR\'s dark rim over the line on their base side.',
        '5. Now line glow: one-sided like WoR\'s, trailing ~20 units behind (left) and fading within ~6 ahead (right); ours is symmetric.',
        '6. Notes: as v2 (edges 9.3 apart, golden, WoR\'s cross-section). Note ends: as WoR (thick) or kept thin: still your call.',
        '7. Sung fill: golden 253,232,10 with warm edges (your rule "the fill is the outline\'s colour", so it follows item 6).',
        '8. Phrase-end bars: same width, dimmer (grey 45 instead of 69).',
        '9. Spoken words and 10. star power: as v2 (bumps touch, caps 6.6, bar 6.9 tall; aqua-white top glow fading by x 1240, a glow under the lyrics, blue fill +9).',
        'CHECKED, ALREADY MATCHING: lyrics (rows 176..199, x-height 182..194.5, colours), the strip\'s dimming (WoR lets 35 % of the venue through, ours 35 %), the lyric band (~90 %), the line stroke.',
        'KEPT AS YOU ASKED (not WoR): xN and phrase boxes 0.9x, the 2x needle, the darker xN gloss.'], size=17, bold_first=True)
    parts += [head, props]

    # full strips
    wi = v2.best_wor_notes_frame(W)
    t0 = 102
    parts.append(v2.tile_text(['A  The whole strip (video scale, 1 px a unit)'], size=17, bold_first=True))
    parts.append(lab(strip(np.asarray(W[wi]).astype(float)), f'WoR ({wi / 2:.0f} s)'))
    parts.append(lab(strip(video(cv(kit.O[t0]))), f'ours 2.11 (t{t0})'))
    parts.append(lab(strip(video(cv(M[t0]))), 'MOCK (ends as WoR)'))
    parts.append(lab(strip(video(cv(Mk[t0]))), 'MOCK (ends kept thin)'))

    # zooms: panel, now line
    k = 3
    parts.append(v2.tile_text(['B  Panel and now line, 3x (left: WoR median of the song; middle: 2.11; right: MOCK)'], size=17, bold_first=True))
    zw = zoom(Wv, 130, 22, 400, 80, k)
    zo = zoom_ours(Omed, 130, 22, 400, 80, k)
    zm = zoom_ours(Mmed, 130, 22, 400, 80, k)
    parts += [lab(fit_w(zw), 'WoR'), lab(fit_w(zo), '2.11'), lab(fit_w(zm), f'MOCK: panel {PANEL_D[1]:+.1f} down / {PANEL_D[0]:+.1f} right, dark dividers, line {LINE_DY[0]:+.1f}')]
    k = 6
    nw = zoom(Wv, 386, 58, 428, 172, k)
    no = zoom_ours(Omed, 386, 58, 428, 172, k)
    nm_ = zoom_ours(Mmed, 386, 58, 428, 172, k)
    parts.append(lab(row3([nw, no, nm_]), 'now line (song medians, 6x): WoR | 2.11 | MOCK (arrowheads, rim, one-sided glow)', 16))
    # sung fill + notes zoom from single frames
    k = 2
    parts.append(lab(row3([zoom(np.asarray(W[wi]).astype(float), 300, 60, 700, 172, k)]), f'WoR notes and sung fill ({wi / 2:.0f} s), 2x', 16))
    parts.append(lab(fit_w(zoom_ours(kit.O[t0], 300, 60, 700, 172, k)), '2.11, 2x', 16))
    parts.append(lab(fit_w(zoom_ours(M[t0], 300, 60, 700, 172, k)), 'MOCK, 2x', 16))

    # table
    tl = ['C  Measured the same way on all three  (item: WoR | 2.11 | MOCK)']
    tl += [f'{r[0]}:   WoR {r[1]}   |   2.11 {r[2]}   |   MOCK {r[3]}' for r in rows]
    parts.append(v2.tile_text(tl, size=16, bold_first=True))

    # spoken (v2's section)
    rowsC = [lab(v2.wor_crop(W[120], 0, 148, 400, 188, 3), 'WoR sung (60 s)')]
    mo, _ = v2.spoken_ours('t180', (255, 226, 20))
    o, m_y, bs = v2.spoken_mock('t180', v2.BAR_RGB['yellow'])
    xs0, xs1 = int(min(b[0] for b in bs) - 30), int(max(b[1] for b in bs) + 30)
    rowsC.append(lab(mo.crop((xs0, 215, xs1, 265)).resize(((xs1 - xs0) * 2, 100), Image.LANCZOS), '2.11, sung'))
    rowsC.append(lab(m_y.crop((xs0, 215, xs1, 265)).resize(((xs1 - xs0) * 2, 100), Image.LANCZOS), 'MOCK, sung: bumps touch, caps 6.6, bar 6.9 tall'))
    rowsC.append(lab(v2.wor_crop(W[208], 20, 148, 420, 188, 3), 'WoR sung in star power (104 s)'))
    _, m_c, _ = v2.spoken_mock('t180', v2.BAR_RGB['cyan'])
    rowsC.append(lab(m_c.crop((xs0, 215, xs1, 265)).resize(((xs1 - xs0) * 2, 100), Image.LANCZOS), 'MOCK, sung in star power'))
    parts.append(v2.tile_text(['D  Spoken words (as v2)'], size=17, bold_first=True))
    parts += [fit_w(r) for r in rowsC]

    # star power
    G = v2.wor_glows(W)
    ts_sp = (164,)
    S = {t: kit.sp_frame(t, G) for t in ts_sp}
    parts.append(v2.tile_text(['E  Star power (video scale): WoR | 2.11 | MOCK (v2\'s glows and blue + this mock\'s lines, panel, arrowheads)'], size=17, bold_first=True))
    parts.append(lab(strip(np.asarray(W[208]).astype(float)), 'WoR star power (104 s)'))
    parts.append(lab(strip(video(cv(ours(164)))), '2.11 star power (t164)'))
    parts.append(lab(strip(video(cv(S[164]))), 'MOCK star power'))

    sheet = v2.stack(parts, 1280, 12)
    sheet.save(OUT)
    print(os.path.abspath(OUT), sheet.size)


if __name__ == '__main__':
    main()
