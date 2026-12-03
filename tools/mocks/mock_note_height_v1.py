"""Mock (nothing built): the vocal notes' outline and the settled sung bar, against WoR.

Measured per column (yel = min(R, G) - B; tools/mock_note_height_v1.py wall_stats, the 2.17 handoff 0.0-new3):
  unsung outline     outer   hole   walls (each, half of its own peak)   wall centres from the note's centre
  WoR (31 frames)    13.72   5.80   3.72 / 4.19                          ~4.89
  ours (2.17 runs)   14.68   4.72   5.00 / 4.96                          ~4.85
  So WoR's notes are not "shorter" with the same walls: its walls are ~1 unit thinner about the same centres (outer
  edge in, hole bigger). Settled sung bar: WoR 13.69 (bar - outline +0.2 in the same frame), ours 15.4 (+0.76): WoR's
  bar flank lies on its outline's, ours ~0.5 further out each side with a longer glow tail.

Rows (canvas units, 3x; then an 8x close-up of each):
  A  WoR's walls: each wall of every unsung outline scaled about its own centre (by k, calibrated so the outline
     measures 2 D_NOTES shorter: 14.64 -> 13.72); the hole grows. The sung bar follows the outline's box (the fill is
     laid on note_outer), each half D_NOTES in.
  B  the sung bar as tall as its outline + 0.2 (WoR's relation): each half of the sung bar D_BAR in.
  A + B  both.
Each column's light (signed, against a straight background line between c - R and c + R) is moved or scaled; the
background stays.

usage: python tools/mock_note_height_v1.py <our run dir> <t> <WoR 720p frame> <out png>
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
from mock_polish_v1 import ours, zoom, side, NOW_X, TOP_Y, BOT_Y  # noqa: E402
from mock_wor_check_v1 import label_rows  # noqa: E402

WOR_NOW_X = 404.9
OUTLINE_NOW, BAR_NOW = 14.64, 15.40          # ours, medians over the 2.17 / 2.17a runs
OUTLINE_WOR, BAR_REL_WOR = 13.72, 0.2
D_NOTES = (OUTLINE_NOW - OUTLINE_WOR) / 2                       # 0.46: the outer edge's move, each side
D_BAR = (BAR_NOW - OUTLINE_NOW - BAR_REL_WOR) / 2               # 0.28
R = 13.0
X0 = -270                                                       # the sung panel's left edge, units from the now line
OUTL_W = 280                                                    # the outline panel's width (units)
VIEW_Y0, VIEW_Y1 = 78, 152                                      # canvas rows shown (the notes sit at ~111-121)
CLOSE_W, CLOSE_H, CLOSE_K = 12, 11, 8                           # close-up: columns, units each side, px a unit
Y0, Y1 = TOP_Y + 4, BOT_Y - 3


def edges(g, half):
    idx = np.nonzero(g >= half)[0]
    if len(idx) == 0:
        return None
    lo, hi = idx[0], idx[-1]
    fl = lo - (g[lo] - half) / max(g[lo] - g[lo - 1], 1e-6) if lo > 0 else float(lo)
    fh = hi + (g[hi] - half) / max(g[hi] - g[hi + 1], 1e-6) if hi < len(g) - 1 else float(hi)
    return fl, fh


def yel_of(a, x):
    r, g, b = a[Y0:Y1, x, 0], a[Y0:Y1, x, 1], a[Y0:Y1, x, 2]
    return np.minimum(r, g) - b


def note_cols(a, x0, x1):
    """{x: (centre row, height, hollow)} for every column holding a yellow note (outline or sung bar)"""
    out = {}
    for x in range(int(x0), int(x1)):
        yel = yel_of(a, x)
        if yel.max() < 120:
            continue
        pk = yel.max()
        e = edges(yel, pk / 2)
        if e is None:
            continue
        h = e[1] - e[0]
        if not 6 <= h <= 26:
            continue
        seg = yel[int(e[0]) + 1:int(e[1])]
        out[x] = (Y0 + (e[0] + e[1]) / 2, h, bool(len(seg) > 4 and seg.min() < pk * 0.5))
    return out


def _cross(g, i0, i1, level):
    a, b = g[i0], g[i1]
    return i0 + (level - a) / (b - a) * (i1 - i0) if b != a else float(i0)


def walls_of(yel):
    """an outline column's walls: ((outer, peak, inner) top, (outer, peak, inner) bottom) in local rows, each edge at
    half of that wall's peak (above the venue outside, above the hole's floor inside); None if not an outline"""
    pk = yel.max()
    if pk < 120:
        return None
    e = edges(yel, pk / 2)
    if e is None or not 8 <= e[1] - e[0] <= 24:
        return None
    lo, hi = int(np.ceil(e[0])), int(np.floor(e[1]))
    seg = yel[lo:hi + 1]
    if len(seg) < 6 or seg.min() >= pk * 0.5:
        return None
    floor, imin, bg = seg.min(), lo + int(np.argmin(seg)), np.median(yel)
    if not lo < imin < hi:
        return None
    t = lo + int(np.argmax(yel[lo:imin]))
    u = imin + 1 + int(np.argmax(yel[imin + 1:hi + 1]))
    out = []
    for p, inward in ((t, 1), (u, -1)):
        pv = yel[p]
        ho, hin = bg + (pv - bg) / 2, floor + (pv - floor) / 2
        k = p
        while 0 < k < len(yel) - 1 and yel[k - inward] >= ho:
            k -= inward
        oe = _cross(yel, k - inward, k, ho) if 0 <= k - inward < len(yel) else float(k)
        k = p
        while 0 < k < len(yel) - 1 and yel[k + inward] >= hin:
            k += inward
        ie = _cross(yel, k, k + inward, hin) if 0 <= k + inward < len(yel) else float(k)
        out.append((oe, float(p), ie))
    return out


def wall_stats(a, x0, x1):
    """medians over the outline columns: outer, hole, top wall, bottom wall"""
    rows = []
    for x in range(int(x0), int(x1)):
        w = walls_of(yel_of(a, x))
        if w:
            (to, _, ti), (bo, _, bi) = w
            rows.append((bo - to, bi - ti, ti - to, bo - bi))
    return np.median(np.array(rows), 0) if rows else np.full(4, np.nan)


def _bg_light(a, x, c):
    ys = np.arange(Y0, Y1, dtype=float)
    out = []
    for ch in range(3):
        col = a[Y0:Y1, x, ch]
        lo, hi = np.interp(c - R, ys, col), np.interp(c + R, ys, col)
        bg = lo + (hi - lo) * np.clip((ys - (c - R)) / (2 * R), 0, 1)
        out.append((col, bg))
    return ys, out


def pull_in(a, cols, amount):
    """each column's light moved toward its centre by amount(x, hollow) units, half by half"""
    out = a.copy()
    for x, (c, _, hollow) in cols.items():
        d = amount(x, hollow)
        if d == 0:
            continue
        ys, chans = _bg_light(a, x, c)
        inside = np.abs(ys - c) <= R
        src = np.where(ys < c, ys - d, ys + d)
        for ch, (col, bg) in enumerate(chans):
            light = np.where(inside, col - bg, 0.0)       # signed: a yellow note is darker than the venue in blue
            # cubic (linear sampling at a fractional offset flattens thin peaks and widens their half-max)
            moved = ndimage.map_coordinates(light, [src - Y0], order=3, mode='constant', cval=0.0)
            moved = np.where((ys < c) & (src >= c) | (ys >= c) & (src < c), 0.0, moved)
            out[Y0:Y1, x, ch] = np.where(inside, bg + moved, col)
    return out


def thin_walls(a, cols, k):
    """every outline column's two walls scaled by k about their own centres (the midpoint of each wall's outer and inner
    half-max edges); the hole's floor and the venue fill what the walls give up"""
    out = a.copy()
    for x, (c, _, hollow) in cols.items():
        if not hollow:
            continue
        w = walls_of(yel_of(a, x))
        if not w:
            continue
        (to, _, ti), (bo, _, bi) = w
        wt, wb = Y0 + (to + ti) / 2, Y0 + (bo + bi) / 2
        cm = Y0 + (ti + bi) / 2                            # the hole's middle: the two halves' border
        ys, chans = _bg_light(a, x, c)
        inside = np.abs(ys - c) <= R
        src = np.where(ys < cm, wt + (ys - wt) / k, wb + (ys - wb) / k)
        src = np.where(ys < cm, np.minimum(src, cm - 0.01), np.maximum(src, cm + 0.01))
        for ch, (col, bg) in enumerate(chans):
            light = np.where(inside, col - bg, 0.0)
            moved = ndimage.map_coordinates(light, [src - Y0], order=3, mode='nearest')
            out[Y0:Y1, x, ch] = np.where(inside, bg + moved, col)
    return out


def measure(a, nx):
    """(outline median, n), (settled sung bar median, n): the handoff's metric"""
    o = note_cols(a, nx + 10, 1270)
    s = note_cols(a, nx - 270, nx - 100)
    oh = [v[1] for v in o.values() if v[2] and 8 <= v[1] <= 24]
    sh = [v[1] for v in s.values() if not v[2] and 8 <= v[1] <= 26]
    return (float(np.median(oh)) if oh else float('nan'), len(oh)), (float(np.median(sh)) if sh else float('nan'), len(sh))


def main(run, t, wor_png, out_png):
    o = ours(run, int(t))
    w = np.asarray(Image.open(wor_png).convert('RGB')).astype(float)
    cols = note_cols(o, NOW_X + X0 - 5, 1275)     # the whole strip (the numbers measure to 1270), not just the view
    near = dict(cols)                    # block ends too dim for the test: their neighbour's centre / kind
    for x in range(int(NOW_X + X0) - 5, 1275):
        if x not in near:
            for dx in (1, -1, 2, -2):
                if x + dx in cols:
                    near[x] = cols[x + dx]
                    break
    sung = lambda x, hollow: (not hollow) and x < NOW_X - 3            # noqa: E731
    endw = lambda x, hollow: (not hollow) and x >= NOW_X + 3           # noqa: E731  (the outlines' end walls)
    # k: the outline measures 2 D_NOTES shorter
    target = measure(o, NOW_X)[0][0] - 2 * D_NOTES
    lo, hi = 0.5, 1.0
    for _ in range(14):
        mid = (lo + hi) / 2
        if measure(thin_walls(o, near, mid), NOW_X)[0][0] > target:
            hi = mid
        else:
            lo = mid
    k = (lo + hi) / 2
    print(f'wall scale k {k:.3f} -> outline target {target:.2f}')

    def variant(notes, bar):
        a = thin_walls(o, near, k) if notes else o
        return pull_in(a, near, lambda x, h: (D_NOTES if notes and (sung(x, h) or endw(x, h)) else 0.0) +
                       (D_BAR if bar and sung(x, h) else 0.0))

    a_, b_, ab = variant(True, False), variant(False, True), variant(True, True)

    def lab(name, a, nx):
        (om, on), (sm, sn) = measure(a, nx)
        so, sh, st, sb = wall_stats(a, nx + 10, 1270)
        return (f'{name}: outline {om:.2f} (hole {sh:.2f}, walls {st:.2f} / {sb:.2f}), settled sung bar {sm:.2f}, '
                f'bar - outline {sm - om:+.2f}')

    def outl_x(a, nx):
        """the 280-unit window right of the now line holding the most unsung outline columns"""
        hx = np.array(sorted(x for x, v in note_cols(a, nx + 5, 1275).items() if v[2]))
        return max((int(np.sum((hx >= s) & (hx < s + OUTL_W))), s) for s in range(int(nx) + 5, 1280 - OUTL_W, 5))[1]

    ow, oo = outl_x(w, WOR_NOW_X), outl_x(o, NOW_X)

    def z(a, nx, ox):
        """the sung panel (the settled bar and the swell, up to just past the now line) | the unsung outline panel"""
        s = a[VIEW_Y0:VIEW_Y1, int(nx + X0):int(nx + 15)]
        u = a[VIEW_Y0:VIEW_Y1, ox:ox + OUTL_W]
        return side(zoom(s, 3), zoom(u, 3), gap=12)

    rows = [
        (lab(f'WoR {os.path.basename(wor_png)} (248 s; 31 frames: 13.72, hole 5.80, walls 3.72 / 4.19, bar 13.69)', w,
             WOR_NOW_X), z(w, WOR_NOW_X, ow)),
        (lab(f'NOW 2.17a {os.path.basename(run)[-6:]} t{int(t):03d} (runs: 14.68, hole 4.72, walls 5.0, bar 15.4)', o,
             NOW_X), z(o, NOW_X, oo)),
        (lab(f'A WoR\'s walls (x{k:.2f} about their centres; the bar follows, {D_NOTES:.2f} in each side)', a_, NOW_X),
         z(a_, NOW_X, oo)),
        (lab(f'B bar to its outline +0.2 (each half {D_BAR:.2f} in)', b_, NOW_X), z(b_, NOW_X, oo)),
        (lab('A + B', ab, NOW_X), z(ab, NOW_X, oo)),
    ]

    def piece(a, x0, x1, hollow, wid=CLOSE_W):
        """wid columns of one kind with a steady centre: (first x, mean centre)"""
        c = note_cols(a, x0, x1)
        xs = [x for x in range(int(x0), int(x1) - wid) if all(x + j in c and c[x + j][2] == hollow for j in range(wid))]
        xs = [x for x in xs if np.ptp([c[x + j][0] for j in range(wid)]) < 0.4]
        x = xs[len(xs) // 2]
        return x, float(np.mean([c[x + j][0] for j in range(wid)]))

    def close(a, x, cy, wid=CLOSE_W):
        """columns x..x + wid, rows cy +- CLOSE_H units, CLOSE_K px a unit (cubic across, repeated along), with dashed
        cyan guides at WoR's outer height"""
        v = (np.arange(-CLOSE_H * CLOSE_K, CLOSE_H * CLOSE_K) + 0.5) / CLOSE_K
        out = np.stack([np.stack([ndimage.map_coordinates(a[:, xx, ch], [cy + v], order=3) for xx in range(x, x + wid)], 1)
                        for ch in range(3)], 2)
        out = np.repeat(out, CLOSE_K, 1)
        for g in (-OUTLINE_WOR / 2, OUTLINE_WOR / 2):
            r = int(np.argmin(np.abs(v - g)))
            out[r, ::4] = (0, 255, 255)
            out[r, 1::4] = (0, 255, 255)
        return out

    pairs = []
    for a, nx, ox in ((w, WOR_NOW_X, ow), (o, NOW_X, oo), (a_, NOW_X, oo), (b_, NOW_X, oo), (ab, NOW_X, oo)):
        src = w if a is w else o
        bx, bc = piece(src, nx - 260, nx - 110, False)
        ux, uc = piece(src, ox, ox + OUTL_W, True)
        pairs.append(side(close(a, bx, bc), close(a, ux, uc), gap=4))
    rows.append((f'close-up {CLOSE_K}x, each piece centred: WoR | NOW | A | B | A + B, each = settled sung bar | unsung '
                 f'outline; dashed cyan = WoR\'s outer height {OUTLINE_WOR}', side(*pairs, gap=20)))
    label_rows(rows).save(out_png)
    for name, a, nx in (('WoR', w, WOR_NOW_X), ('now', o, NOW_X), ('A', a_, NOW_X), ('B', b_, NOW_X), ('A+B', ab, NOW_X)):
        print(f'{name:4s}', measure(a, nx), 'walls (outer, hole, top, bottom)', np.round(wall_stats(a, nx + 10, 1270), 2))
    print(out_png)


if __name__ == '__main__':
    main(*sys.argv[1:5])
