"""Mock (2026-12-03, user: "this is a previous version, single highway, observe how the note doesnt appear on top of the
border of the highway and there clearly is the border i'm mentioning"; "Mock first"): the 3-highway border back where
it sat before 2.08, so the outer-lane notes stop covering it. Fits (px, y 600 / 975): the border line today vs 2.07
(mapped) differs by 14 / 4 px on every edge.

Measured (runs 2.07 band-20261110-223324 vs 2.19b / 2.20 / 2.20a, static medians, every highway mapped by its strike
rings: centre + lane spacing): notes, rings, strings, SP bars, tubes all scale with K3 about the highway centre, but
the border sprite (the DE's sidebar with WoR_HUD_border) keeps its K = 1 lean. On all six edges its line sits inward of
2.07's by ~14 px at the top of the highway (y 600) down to ~6 px at y 975, so it slides under the notes going up.

The mock: in each border's strip, the 2.07 border (its static median, mapped into 2.20a's geometry) under the 2.20a
frame's notes. The 2.07 strip's black gap between the fretboard and the border (nothing drawn; the venue was black
then) shows the venue, sampled beyond the outer pieces on the same row.
usage: python tools/mock_hw3_border_v1.py <out.png> [frame, default band-20261203-010635/3g1v_t048.png]"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
RES = os.path.join(_TOOLS, '..', 'tests', 'results')
RUN07 = 'band-20261110-223324'                       # plugin 2.07, K = 1 (the last build before K3)
STATIC20 = [('band-20261202-233433', 't035 t040 t045 t050 t055 t060'),   # 2.19b
            ('band-20261203-004226', 't039 t043 t049 t053 t059'),        # 2.20
            ('band-20261203-010635', 't032 t038 t042 t048 t052')]        # 2.20a (t057 SP, t073 desktop left out)
# more frames with the same layout (K3 0.915 / SEP3 0 since 2.13), other songs: Deadbolt's orange streams sit on the
# border in most of its frames, so its median alone keeps notes there
STATIC20_MORE = ['band-20261202-023418', 'band-20261202-034326', 'band-20261202-121532', 'band-20261202-212901']
# highway centres (px) and lane spacing at the strikeline, from the R / B strike rings' medians
C07 = {'L': 632.0, 'M': 1280.0, 'R': 1928.0}
C20 = {'L': 672.75, 'M': 1280.1, 'R': 1887.5}
K = 91.25 / 99.5                                     # measured lane spacing ratio (K3 0.915)
Y0, Y1 = 588, 1000                                   # rows with the border above the strikeline area
CROP = (700, 520, 920, 820)                          # the user's spot: left highway, right edge at the multiplier


def load(path):
    return np.asarray(Image.open(path).convert('RGB'))


def static20():
    fs = [os.path.join(RES, r, f'3g1v_{t}.png') for r, ts in STATIC20 for t in ts.split()]
    for r in STATIC20_MORE:
        d = os.path.join(RES, r)
        g = sorted(f for f in os.listdir(d) if f.startswith('3g1v_t') and f.endswith('.png'))
        fs += [os.path.join(d, f) for f in g[:-4:3]]  # every 3rd, the results screen at the end left out
    return np.median(np.stack([load(f)[Y0 - 10:Y1 + 10] for f in fs]), 0), Y0 - 10


def static07():
    d = os.path.join(RES, RUN07)
    fs = sorted(f for f in os.listdir(d) if f.startswith('3g1v_t') and f.endswith('.png'))[:40]
    return np.median(np.stack([load(os.path.join(d, f)) for f in fs]), 0)


def hw_of(x):
    return 'L' if x < 940 else ('M' if x < 1640 else 'R')


def map07(T):
    """2.07's static frame in 2.20a's geometry (each highway scaled by K about its centre)"""
    xs = np.arange(T.shape[1])
    x07 = np.array([C07[hw_of(x)] + (x - C20[hw_of(x)]) / K for x in xs])
    out = np.empty_like(T)
    for y in range(T.shape[0]):
        for c in range(3):
            out[y, :, c] = np.interp(x07, xs, T[y, :, c])
    return out


def find_line(img, y, guess, win=14):
    """the border's light line: the brightest low-saturation px within win of guess"""
    row = img[y].astype(float)
    br, sat = row.mean(1), row.max(1) - row.min(1)
    xs = np.arange(int(guess - win), int(guess + win) + 1)
    sc = np.where(sat[xs] < 30, br[xs], 0)
    return xs[int(np.argmax(sc))]


def fit_line(img, guess_fn):
    ys = np.arange(600, 990, 5)
    xs = np.array([find_line(img, y, guess_fn(y)) for y in ys], float)
    keep = np.ones(len(ys), bool)
    for _ in range(3):                                 # drop the rows where something else won (rings, notes)
        p = np.polyfit(ys[keep], xs[keep], 1)
        keep = np.abs(np.polyval(p, ys) - xs) < 2.5
    return p


def edges():
    """(highway, side) -> guess function for the line, from the left highway's right edge (same container shape)"""
    base = lambda y: 776 + 0.35 * (y - 620) - C20['L']
    return {(h, s): (lambda y, h=h, s=s: C20[h] + s * base(y)) for h in 'LMR' for s in (1, -1)}


def mock(F, S, Tm, lines):
    """F: the frame to mock (2.20a), S: 2.20a static, Tm: 2.07 static mapped. lines[(h, s)] = (pS, pT)"""
    from scipy import ndimage
    out = F.astype(float).copy()
    Ff, Sf, Tf = F.astype(float), S.astype(float), Tm.astype(float)
    C = np.zeros(F.shape[:2], bool)                    # the border strips
    Z = np.zeros(F.shape[:2], bool)                    # where the frame's notes can be (up to the 2.07 line + 6 px)
    tgt = np.zeros(F.shape, float)
    for (h, s), (pS, pT) in lines.items():
        for y in range(Y0, Y1):
            xS, xT = np.polyval(pS, y), np.polyval(pT, y)
            # the 2.07 band's far end: first px past its line that is venue-black, a bar (saturated) or a tube rim
            x, end = int(round(xT)) + 4 * s, None
            for _ in range(40):
                v = Tf[y, x]; br = v.mean(); sat = v.max() - v.min()
                if br < 8 or sat > 60 or br > 95:
                    end = x; break
                x += s
            if end is None:
                continue
            # the venue's colour on this row: the first run of 4 venue px (black in 2.07) past the outer pieces
            ven, x, run = None, end, 0
            for _ in range(160):
                run = run + 1 if Tf[y, x].mean() < 6 else 0
                if run >= 4:
                    ven = Ff[y, x - 3 * s:x + s:s].mean(0) if s > 0 else Ff[y, x:x + 4].mean(0); break
                x += s
            if ven is None:
                ven = np.array([20.0, 20.0, 24.0])
            lo = int(np.floor(xS)) - 3 * s                 # from just inside today's line ...
            for x in range(lo, end + 2 * s, s):            # ... to the 2.07 band's far end
                t = Tf[y, x]
                # 2.07 drew over a black venue: dark px are partly see-through (anti-aliased edges, the gap)
                cov = np.clip((t.mean() - 4) / 14, 0, 1)
                C[y, x] = True
                tgt[y, x] = t + ven * (1 - cov)
                # the frame's notes stay on top (drawn over the border in game too); they end a few px past the
                # 2.07 line, so past that everything differing from the static frame is venue
                Z[y, x] = (x - (xT + 6 * s)) * s < 0
    N = (np.abs(Ff - Sf).sum(2) > 60) & Z
    N = ndimage.binary_fill_holes(ndimage.binary_closing(N, iterations=2)) & Z   # the notes' dark rims too
    m = C & ~N
    out[m] = tgt[m]
    return out.clip(0, 255).astype(np.uint8)


def main():
    outp = sys.argv[1]
    fpath = sys.argv[2] if len(sys.argv) > 2 else os.path.join(RES, 'band-20261203-010635', '3g1v_t048.png')
    F = load(fpath)
    Sb, y0 = static20()
    S = F.astype(float).copy()
    S[y0:y0 + Sb.shape[0]] = Sb                        # rows outside Y0..Y1 are never used
    T = static07()
    Tm = map07(T)
    lines = {}
    G = edges()
    for h in 'LMR':
        # each highway is symmetric about its centre (checked on L / R: the left fits = the mirrored right fits within
        # 0.4 px); the drum highway's left edge has other pieces in the way in 2.07, so both sides use the right fit
        pS, pT = fit_line(S, G[(h, 1)]), fit_line(Tm, G[(h, 1)])
        mir = lambda p, c=C20[h]: np.array([-p[0], 2 * c - p[1]])
        lines[(h, 1)], lines[(h, -1)] = (pS, pT), (mir(pS), mir(pT))
    for e in lines:
        pS, pT = lines[e]
        print(e, 'line today %.1f..%.1f px, 2.07 %.1f..%.1f px (y 600..975); shift %+.1f / %+.1f' % (
            np.polyval(pS, 600), np.polyval(pS, 975), np.polyval(pT, 600), np.polyval(pT, 975),
            np.polyval(pT, 600) - np.polyval(pS, 600), np.polyval(pT, 975) - np.polyval(pS, 975)))
    M = mock(F, S, Tm, lines)
    # reference: a 2.07 frame with orange notes at the spot, mapped
    ref = map07(load(os.path.join(RES, RUN07, '3g1v_t106.png')).astype(float)).clip(0, 255).astype(np.uint8)
    z = 2
    cw, ch = (CROP[2] - CROP[0]) * z, (CROP[3] - CROP[1]) * z
    top = [('NOW (2.20a, run 010635 t048)', F), ('MOCK: border as before 2.08', M), ('2.07 (11-10, t106), same scale', ref)]
    fw, fh = 1280, 540
    W = max(3 * cw + 20, 2 * fw + 10)
    sheet = Image.new('RGB', (W, 28 + ch + 28 + fh + 28 + 60), (32, 32, 32))
    d = ImageDraw.Draw(sheet)
    for i, (lab, im) in enumerate(top):
        x = i * (cw + 10)
        sheet.paste(Image.fromarray(im).crop(CROP).resize((cw, ch), Image.LANCZOS), (x, 28))
        d.text((x + 4, 8), lab, fill=(255, 255, 255))
    y2 = 28 + ch + 28
    for i, (lab, im) in enumerate(top[:2]):
        x = i * (fw + 10)
        sheet.paste(Image.fromarray(im).resize((fw, fh), Image.LANCZOS), (x, y2))
        d.text((x + 4, y2 - 20), lab + ' (whole frame, half size)', fill=(255, 255, 255))
    d.text((4, y2 + fh + 10),
           'Since 2.08 the band highways are narrowed (K3) but their border keeps the 1-highway lean, so it slides inward '
           'under the notes toward the top (14 px at the top of the highway, 4 px at the strikeline, all six edges).\n'
           'Mock: the border at its 2.07 place on all six edges, today\'s notes and venue. The thin strip between the '
           'fretboard and the border shows the venue (it was black before 2.16).', fill=(230, 230, 230))
    sheet.save(outp)
    print('wrote', outp)


if __name__ == '__main__':
    main()
