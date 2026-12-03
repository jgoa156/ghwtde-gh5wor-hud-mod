"""Mock v2 of the vocal HUD against WoR's full-band footage (user 2026-11-26: "focus on vocals overall, specially details,
positioning, stroke width and that sort of stuff, as well as star power itself"; then "Mock all").

WoR: C:\\Users\\rockb\\OneDrive\\Videos\\GH\\WOR Full Band.mp4 (Psychosocial, 720p = 1 px a unit, the vocal strip crop
1280 x 280, 2 frames a second, per-pixel temporal medians take the moving venue out). Ours: the 2.11 full-song run
(2560 x 1080, 1.5 px a unit, the 16:9 area x 320..2240 = canvas 0..1280). Every fix is drawn over the real 2.11 frames and
measured the same way as the WoR frames.

  1. lines      WoR's bright rows at 66.4 / 167.4 (the video); ours 63.1 / 165.1: top 3.3 down, bottom 2.3 down
  2. notes      edges 9.3 apart (ours 10.6), golden 255,235,22 (ours 253,251,78), a wider orange glow; ends: kept thin or
                as WoR measures them (4.4 units FWHM)
  3. spoken     bumps touch at the base in a V (no 8-unit gap), caps 6.6 wide, the sung bar 6.9 tall from the line up to
                mid-bump, starting 3 units inside the flat top
  4. star power the top glow aqua-white (FWHM ~19), from the panel's right edge to the screen's right edge; a second
                glow under the lyrics; the blue fill 5x fainter (0,0,9 against 0,0,41)

usage: python tools/mock_vocal_wor_v2.py [run folder] [scratch folder for the WoR cache]
Out: docs/mocks/mock_vocal_wor_v2.png
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage, optimize

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
HERE = _TOOLS
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
RUN = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, 'tests', 'results', 'band-20261126-015039')
SCR = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(ROOT, 'tests', 'results', '_wor_cache')
VIDEO = r'C:\Users\rockb\OneDrive\Videos\GH\WOR Full Band.mp4'
OLD_RUN = os.path.join(ROOT, 'tests', 'results', 'band-20261110-063120')    # the spoken words' red bars (t178 / t180)
OUT = os.path.join(ROOT, 'docs', 'mocks', 'mock_vocal_wor_v2.png')
sys.argv = [sys.argv[0], RUN, SCR]
import mock_notes_v2 as m2  # noqa: E402
import mock_notes_v3 as m3  # noqa: E402
import wor_vocals as wv  # noqa: E402

U = 1.5
X0 = 320                                  # frame px of canvas x 0
TOP_Y, BOT_Y = 63.09, 165.09              # ours, canvas units (2.11 run, bright rows)
WOR_TOP, WOR_BOT = 66.36, 167.37          # the video bright rows (the lyrics match the video rows exactly, so no offset)
SPR_NOW = 406.0                           # the now line's canvas x
Q = np.arange(-12, 12.01, 0.5)


# ---------------------------------------------------------------------------------------------------------- WoR frames
def wor_all():
    """(n, 280, 1280, 3) uint8, the video's top 280 rows at 2 frames a second (index i = i / 2 seconds); cached"""
    os.makedirs(SCR, exist_ok=True)
    f = os.path.join(SCR, 'wfb_all.npy')
    if os.path.exists(f):
        return np.load(f, mmap_mode='r')
    tmp = os.path.join(SCR, 'wfb')
    os.makedirs(tmp, exist_ok=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', VIDEO, '-vf', 'fps=2,crop=1280:280:0:0',
                    os.path.join(tmp, 'v%04d.png')], check=True)
    fs = sorted(os.path.join(tmp, n) for n in os.listdir(tmp) if n.startswith('v'))
    a = np.stack([np.asarray(Image.open(p).convert('RGB')) for p in fs])
    np.save(f, a)
    return a


def ours(t):
    """the run's frame t (full 2560 x 1080, float)"""
    return np.asarray(Image.open(os.path.join(RUN, f'3g1v_t{t:03d}.png')).convert('RGB')).astype(float)


def canvas(a):
    """the 16:9 area, canvas units 0..1280, y 0..280 (px)"""
    return a[:420, X0:X0 + 1920]


def lab_font(n):
    for f in ('arialbd.ttf', 'arial.ttf'):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            pass
    return ImageFont.load_default()


def label(im, text, size=20):
    d = ImageDraw.Draw(im)
    f = lab_font(size)
    d.rectangle((0, 0, d.textlength(text, font=f) + 12, size + 10), fill=(0, 0, 0))
    d.text((6, 4), text, fill=(255, 220, 90), font=f)
    return im


# ------------------------------------------------------------------------------------------------------------- lines
def shift_lines(a, top_u=WOR_TOP - TOP_Y, bot_u=WOR_BOT - BOT_Y, xn=SPR_NOW, x_from=388.0):
    """The two lines (and the arrowheads) moved down, right of canvas x_from (left of it the vocal panel sits on the top
    line): the line's profile (the median over clean columns) is taken out and put back shifted (sub-pixel, linear); the
    columns of the now line move as a block (arrowheads, the bolt). a = a full frame (2560 x 1080)."""
    a = a.copy()
    xs0 = X0 + int(x_from * U)
    cols = np.r_[X0 + int(430 * U):X0 + int(790 * U), X0 + int(830 * U):X0 + int(1200 * U)]
    for ypx, du in ((TOP_Y * U, top_u), (BOT_Y * U, bot_u)):
        d = du * U
        r0, r1 = int(ypx) - 10, int(ypx) + 22
        P = np.median(a[r0:r1][:, cols], axis=1)                         # rows x 3
        P = np.where(P > 2, P, 0)
        far = X0 + int(round(xn * U))
        block = (far - 16, far + 17)
        old = a[r0:r1].copy()
        a[r0:r1, xs0:] = np.clip(a[r0:r1, xs0:] - P[:, None, :], 0, 255)
        rows = np.arange(r0, r1)
        sh = np.stack([np.interp(rows - d, rows, P[:, c], left=0, right=0) for c in range(3)], 1)
        a[r0:r1, xs0:] += sh[:, None, :]
        src = rows - d
        i0 = np.clip(np.floor(src - r0).astype(int), 0, r1 - r0 - 2)
        f = np.clip(src - r0 - i0, 0, 1)[:, None, None]
        mv = old[i0, block[0]:block[1]] * (1 - f) + old[i0 + 1, block[0]:block[1]] * f
        edge = a[r0 - 1, block[0]:block[1]] if d > 0 else a[r1, block[0]:block[1]]
        mv[src < r0] = edge
        a[r0:r1, block[0]:block[1]] = mv
    return a.clip(0, 255)


# ------------------------------------------------------------------------------------------------------------- notes
CUR = m3.PROP                              # 2.07..2.11 notes (mock_notes_v3 PROPOSED, approved and built)
QK = 1.15                                  # the game draws a note sprite QK x mock_notes_v3's QUAD_H tall (calibrated on the 2.11 run)
QH = m3.QUAD_H * QK
CUR_COL = dict(rgb=wv.NOTE_RGB, glow=wv.NOTE_GLOW, core=wv.NOTE_CORE)


def set_cols(rgb, glow, core):
    wv.NOTE_RGB, wv.NOTE_GLOW, wv.NOTE_CORE = (tuple(int(round(v)) for v in c) for c in (rgb, glow, core))
    m3._tex.clear()


def visible_span(i, p):
    t = m3.note_tex(i, p)
    m = m2.yellow(t[..., :3] * t[..., 3:] * 255).any(0)
    xs = np.where(m)[0]
    return xs[0] / t.shape[1], (xs[-1] + 1) / t.shape[1]


def sprites(a, p=CUR):
    """each unsung note's sprite (x0, x1, cy, yellow box) from its yellow extent and the texture's visible span"""
    out = []
    for x0, x1, y0, y1 in m2.notes(a, m2.HW):
        inside = a[y0 + 4:y1 - 4, x0 + 6:x1 - 6].mean() if x1 - x0 > 14 else 0
        if inside > 150:
            continue
        w = x1 - x0
        for _ in range(3):
            i = m3.band(w / U)
            f0, f1 = visible_span(i, p)
            w = (x1 - x0) / (f1 - f0)
        sx0 = x0 - f0 * w
        out.append((sx0, sx0 + w, (y0 + y1) / 2, (x0, x1, y0, y1)))
    return out


def redraw(clean, sp, tex):
    """the notes drawn over `clean`: tex = a note texture per length band i (an array), or the parameter dict of
    mock_notes_v3.note_tex (the 2.11 notes)"""
    a = clean.copy()
    for sx0, sx1, cy, _ in sp:
        i = m3.band((sx1 - sx0) / U)
        m3.blit(a, m3.note_tex(i, tex) if isinstance(tex, dict) else tex(i), sx0, sx1 - sx0, cy, QH)
    return a


def note_profiles(frames, s):
    """median vertical (R, G, B) profile through the middle of the hollow notes on a dark background, centred on the
    midpoint of the two walls (q -12..12 units), as the WoR frames were measured"""
    def yellow(a):
        r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
        return (r > 170) & (g > 150) & (b < 110) & (r - b > 110)
    out = []
    for a in frames:
        y0, y1, xo = int(72 * s), int(162 * s), int(420 * s)
        lab, _ = ndimage.label(yellow(a[y0:y1, xo:]))
        for sl in ndimage.find_objects(lab):
            h, w = (sl[0].stop - sl[0].start) / s, (sl[1].stop - sl[1].start) / s
            if w < 18 or h < 6 or h > 20:
                continue
            cy = (y0 + (sl[0].start + sl[0].stop) / 2) / s
            xs, xe = xo + sl[1].start, xo + sl[1].stop
            cw = xe - xs
            col = a[:, xs + int(cw * .3):xs + int(cw * .7)].astype(float).mean(1)
            yy = (np.arange(a.shape[0]) + 0.5) / s
            pr = np.stack([np.interp(cy + Q, yy, col[:, c]) for c in range(3)], 1)
            if pr[:3].mean() > 60 or pr[-3:].mean() > 60:
                continue
            v = pr[:, 0] + pr[:, 1]
            c = len(v) // 2
            i1, i2 = v[:c].argmax(), c + v[c:].argmax()
            m = (Q[i1] + Q[i2]) / 2
            out.append(np.stack([np.interp(Q + m, Q, pr[:, k]) for k in range(3)], 1))
    return np.median(out, 0), len(out)


def peak_spacing(p):
    v = p[:, 0] + p[:, 1]
    c = len(v) // 2

    def sub(i):
        a, b, cc = v[i - 1], v[i], v[i + 1]
        return i + 0.5 * (a - cc) / (a - 2 * b + cc)
    return (sub(c + int(v[c:].argmax())) - sub(int(v[:c].argmax()))) * 0.5


def render_tex_profile(tex, L=150.0, ss=4):
    """the vertical profile of a single note of L units drawn from the texture `tex` by the real pipeline, supersampled
    ss x then averaged to our 1.5 px a unit (no sprite-edge rounding), measured like a frame"""
    h = (int(QH) + 40) // 2 * 2
    a = np.zeros((h * ss, int((L + 40) * U) * ss, 3))
    m3.blit(a, tex, 20 * U * ss, L * U * ss, h * ss / 2, QH * ss)
    cw = int(L * U * ss)
    a = a[:, int(20 * U * ss + cw * .3):int(20 * U * ss + cw * .7)].mean(1)
    a = a.reshape(h, ss, 3).mean(1)
    yy = (np.arange(h) + 0.5) / U
    cy = h / 2 / U
    pr = np.stack([np.interp(cy + Q, yy, a[:, c]) for c in range(3)], 1)
    v = pr[:, 0] + pr[:, 1]
    c = len(v) // 2
    m = (Q[v[:c].argmax()] + Q[c + v[c:].argmax()]) / 2
    return np.stack([np.interp(Q + m, Q, pr[:, k]) for k in range(3)], 1)


def note_render_profile(p, L=150.0, ss=4):
    return render_tex_profile(m3.note_tex(m3.band(L), p), L, ss)


DQ = np.arange(-8, 8.01, 0.5)


def end_profile(frames, s):
    """median luminance profile ((R+G)/2) across the notes' end walls on a dark background, both ends folded onto one
    (distance from the wall's peak in units, -8..8), and the peak of the top / bottom wall's luminance beside it"""
    def yellow(a):
        r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
        return (r > 170) & (g > 150) & (b < 110) & (r - b > 110)
    out = []
    for a in frames:
        y0, y1, xo = int(72 * s), int(162 * s), int(420 * s)
        lab, _ = ndimage.label(yellow(a[y0:y1, xo:]))
        for sl in ndimage.find_objects(lab):
            h, w = (sl[0].stop - sl[0].start) / s, (sl[1].stop - sl[1].start) / s
            if w < 24 or h < 6 or h > 20 or xo + sl[1].stop >= a.shape[1] - 4:
                continue
            cy = y0 + (sl[0].start + sl[0].stop) // 2
            row = a[cy - int(s):cy + int(s) + 1].astype(float).mean(0)
            lum = (row[:, 0] + row[:, 1]) / 2
            xx = (np.arange(a.shape[1]) + 0.5) / s
            for xe, sign in (((xo + sl[1].start) / s + 4, 1), ((xo + sl[1].stop) / s - 4, -1)):
                pr = np.interp(xe + sign * DQ, xx, lum)
                if pr[:3].mean() > 40 and pr[-3:].mean() > 40:
                    continue
                if (pr[:3].mean() if sign > 0 else pr[-3:].mean()) > 40:      # the outside must be dark
                    continue
                i = int(np.argmax(pr))
                out.append(np.interp(DQ + DQ[i], DQ, pr))
    return np.median(out, 0), len(out)


def clean_v(vp):
    """the vertical profile folded onto its centre (the venue lights one side more), the dark floor taken out"""
    v = (vp + vp[::-1]) / 2
    floor = v[np.abs(Q) >= 11.5].mean(0)
    return np.clip(v - floor, 0, 255)


def prof_tex(i, V, Hn, hpeak=1.0, wall_dx=0.9):
    """A note texture drawn from measured profiles (no outline fitting): V = the vertical profile through the note's
    middle (Q, units from its centre, RGB, both walls), Hn = the end wall's profile (DQ, peak 1), hpeak its brightness
    against the top / bottom walls. One texel = the quad's 1/32 (QH/U/32 units tall), 1024 across the band's middle."""
    W, H = 1024, 32
    L = wv.NOTE_BANDS[i] * 2 ** 0.25
    inset = min(5.0, 0.15 * L)
    xs = (np.arange(W) + 0.5) / W * L
    qh = QH / U
    ys = (np.arange(H) + 0.5 - 16) * qh / 32
    vy = np.stack([np.interp(ys, Q, V[:, c], left=0, right=0) for c in range(3)], 1)         # H x 3
    xe0, xe1 = inset + wall_dx, L - inset - wall_dx
    # window of the top / bottom walls: 1 between the end walls' centres, 0.5 on them, 0 beyond
    win = np.clip((np.minimum(xs - xe0, xe1 - xs)) / 1.0 + 0.5, 0, 1)
    top = vy[:, None, :] * win[None, :, None]
    peak = V[np.abs(Q) <= 6].max(0)
    hh = np.interp(np.abs(xs - xe0), DQ[DQ >= 0], Hn[len(DQ) // 2:], right=0) + np.interp(np.abs(xs - xe1), DQ[DQ >= 0], Hn[len(DQ) // 2:], right=0)
    ywin = np.clip((np.abs(Q).max() * 0 + 4.66 + 0.9 - np.abs(ys)) / 1.2, 0, 1)
    end = hh[None, :, None] * hpeak * peak[None, None, :] * ywin[:, None, None]
    val = np.maximum(top, end)
    a = np.clip(val.max(2) / 255, 0, 1)
    rgb = np.where(a[..., None] > 0.004, val / np.maximum(a[..., None], 0.004), 0)
    return np.concatenate([np.clip(rgb / 255, 0, 1), a[..., None]], 2)


def calibrate_v(wt, Hn, iters=4):
    """V so that the note drawn from it measures as WoR's profile (the video's own softness and ours add up: each step
    puts back what the render lost)"""
    Vt = clean_v(wt)
    V = Vt.copy()
    for _ in range(iters):
        r = render_tex_profile(prof_tex(m3.band(150.0), V, Hn))
        V = np.clip(V + 0.9 * (Vt - r), 0, 255)
        V = (V + V[::-1]) / 2
    return V, float(np.sqrt(((r - Vt)[np.abs(Q) <= 10] ** 2).mean()))


# --------------------------------------------------------------------------------------------------- sections A and B
def norm_end(p):
    f = p[np.abs(DQ) >= 6.5].mean()
    q = np.clip(p - f, 0, None)
    return q / q.max()


def crop_units(a, x0, y0, x1, y1, k=2):
    """canvas units (x0, y0)-(x1, y1) of a full frame a (ours) at k x our px (1.5 px a unit -> k / 1.5 x)"""
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).crop((int(X0 + x0 * U), int(y0 * U), int(X0 + x1 * U), int(y1 * U)))
    return im.resize((int((x1 - x0) * k), int((y1 - y0) * k)), Image.LANCZOS)


def wor_crop(w, x0, y0, x1, y1, k=2):
    return Image.fromarray(np.asarray(w)[y0:y1, x0:x1]).resize((int((x1 - x0) * k), int((y1 - y0) * k)), Image.LANCZOS)


def notes_mock(W, frames_t=(96, 98, 100, 102, 104, 106, 110, 116, 120, 124, 126, 128, 130, 138)):
    """sections A + B: the notes + lines re-drawn on the 2.11 frames. Returns the textures' data and the measures"""
    wt, nw = note_profiles([np.asarray(W[i]) for i in range(40, 580)], 1)
    we, _ = end_profile([np.asarray(W[i]) for i in range(40, 580)], 1)
    set_cols(wv.NOTE_RGB, wv.NOTE_GLOW, wv.NOTE_CORE)
    po, _ = note_profiles([ours(t)[:420, X0:X0 + 1920] for t in range(90, 181, 2)], 1.5)
    oe, _ = end_profile([ours(t)[:420, X0:X0 + 1920] for t in range(90, 181, 2)], 1.5)
    Hw, Ho = norm_end(we), norm_end(oe)
    hp_o = float((oe.max() - oe[np.abs(DQ) >= 6.5].mean()) / ((po[:, 0].max() + po[:, 1].max()) / 2))
    V, rm = calibrate_v(wt, Hw)
    texf = {'wor': lambda i: prof_tex(i, V, Hw, 0.99), 'kept': lambda i: prof_tex(i, V, Ho, hp_o)}
    return dict(wt=wt, we=we, po=po, oe=oe, V=V, texf=texf, hp_o=hp_o, calib=rm)


def redraw_frames(texf, ts, lines=True):
    out = {}
    for t in ts:
        a = ours(t)
        sp = sprites(a)
        clean = m2.erase(a, [s[3] for s in sp]) if sp else a
        if lines:
            clean = shift_lines(clean)
        out[t] = redraw(clean, sp, texf) if sp else clean
    return out


# ------------------------------------------------------------------------------------------------ section C: spoken
import mock_spoken_wor_v1 as sp1  # noqa: E402

SPK_CAP, SPK_H = 6.6, 10.9                  # WoR: caps 6.6 units wide (ours 5.0), bumps 10.9 high (ours 11.2)
BAR_RGB = {'yellow': (247, 236, 34), 'cyan': (18, 201, 212)}
BAR_H, BAR_DY, BAR_IN, BAR_SIGMA = 6.9, -0.5, 3.0, 0.9      # the sung bar: height, centre above the line, inset in the flat top


def bar_fill(m, bs, colour, upto=None):
    """WoR's sung bar: a soft-edged bar 6.9 tall centred 0.5 above the base line, from 3 units inside the flat top's start
    to 3 units inside its end (or the now line)"""
    a = np.asarray(m).astype(float)
    layer = np.zeros(a.shape[:2])
    for b0, b1 in bs:
        x0, x1 = b0 + SPK_CAP * U + BAR_IN * U, b1 - SPK_CAP * U - BAR_IN * U
        if upto is not None:
            x1 = min(x1, upto)
        if x1 <= x0:
            continue
        yc = sp1.BOT_Y + BAR_DY * U
        layer[int(round(yc - BAR_H * U / 2)):int(round(yc + BAR_H * U / 2)), int(round(x0)):int(round(x1))] = 1
    al = ndimage.gaussian_filter(layer, BAR_SIGMA * U)[..., None]
    out = a * (1 - al) + np.array(colour, float) * al
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))


def spoken_mock(t, colour=None, upto=None, cap=SPK_CAP, gap=0.0, h=SPK_H):
    o = sp1.frame(t)
    notes = sp1.red_notes(o)
    m = o.copy()
    sp1.erase_bars(m, notes)
    sp1.CAP, sp1.MIN_GAP, sp1.H = cap * U, gap * U, h * U
    bs = sp1.bumps(notes)
    m = sp1.raise_line(m, bs)
    if colour:
        m = bar_fill(m, bs, colour, upto)
    return o, m, bs


def spoken_ours(t, colour=None):
    """the 2.11 design on the same frames: caps 5.0, 8 units between bumps, the 4.6 tall bar centred on the line"""
    o = sp1.frame(t)
    notes = sp1.red_notes(o)
    m = o.copy()
    sp1.erase_bars(m, notes)
    sp1.CAP, sp1.MIN_GAP, sp1.H = 5.0 * U, 8.0 * U, 11.15 * U
    bs = sp1.bumps(notes)
    m = sp1.raise_line(m, bs)
    if colour:
        m = sp1.fill(m, bs, colour)
    return m, bs


def bump_geometry(ys_units, base):
    """(height, cap width, min gap between the bumps' bases) from the per-column y (units) of the bottom line's brightest
    row: a bump = columns above base - 1; cap = the run from base - 1 up to 1 below the top"""
    h = float(base - np.median(ys_units[ys_units < base - 8]))
    up = ys_units < base - 1.0
    runs, x = [], 0
    while x < len(up):
        if up[x]:
            e = x
            while e < len(up) and up[e]:
                e += 1
            runs.append((x, e))
            x = e
        else:
            x += 1
    return h, runs


# --------------------------------------------------------------------------------------------- section D: star power
def sp_sets(W):
    sp = [i for i in range(len(W)) if 101 <= i / 2 <= 108.5 or 144 <= i / 2 <= 152.5 or 216 <= i / 2 <= 229.5]
    ns = [i for i in range(40, 580, 3) if not any(a <= i / 2 <= b for a, b in ((99, 111), (142, 154), (214, 232)))]
    return sp, ns


def smooth(v, n):
    k = np.ones(n) / n
    return np.convolve(np.pad(v, n, mode='edge'), k, 'same')[n:-n]


def wor_glows(W):
    """WoR's star power glows, SP frames minus the others (medians over the frames; the venue's blue lighting offset
    taken out): the top glow's vertical profile (RGB by video row) and its horizontal envelope, and the same for the
    glow under the lyrics. Video px = units."""
    sp, ns = sp_sets(W)
    Msp = np.median(np.asarray(W[sp]).astype(float), axis=0)
    Mns = np.median(np.asarray(W[ns]).astype(float), axis=0)
    D = Msp - Mns
    off = D[34:43, 450:1000].mean((0, 1))
    off2 = D[96:104, 450:1000].mean((0, 1))                                    # below the glow: the venue alone
    prof = D[:, 450:1000].mean(1)
    prof[:67] -= off
    prof[67:] -= off2
    Tv = np.clip(prof, 0, 255)                                                 # 280 x 3, by row
    Ex = smooth(np.clip(D[58:62, :, 1].mean(0) - off[1], 0, None), 9)
    Ex = Ex / max(1.0, Ex[450:520].mean())
    offl = D[226:236, 200:1000].mean((0, 1))
    Lv = np.clip(D[:, 200:1000].mean(1) - offl, 0, 255)
    El = smooth(np.clip(D[203:207, :, 1].mean(0) - offl[1], 0, None), 9)
    El = El / max(1.0, El[300:900].mean())
    return dict(Tv=Tv, Ex=Ex, Lv=Lv, El=El, off=off, offl=offl, sp=sp, ns=ns)


def our_sp_glow_layer():
    """our 2.11 top glow as the game draws it: wv._sp_glow()'s alpha over 64 units centred on the top line, cyan (0, 255,
    255); the sprite is full-width (1280), so the ultrawide add-on stretches it over the whole 2560 px frame: an additive
    (420, 1920, 3) layer in our px (the crop of the 16:9 area)"""
    g = np.asarray(wv._sp_glow().getchannel('A')).astype(float) / 255             # 64 x 512
    t = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((2560, 96), Image.BILINEAR)).astype(float) / 255
    L = np.zeros((420, 2560, 3))
    y0 = int(round(TOP_Y * U - 48))
    L[y0:y0 + 96, :, 1] = t * 255
    L[y0:y0 + 96, :, 2] = t * 255
    return L[:, X0:X0 + 1920]


SP_BLUE_KEEP = 9.0                          # WoR's strip in star power: +8..14 blue over a dark venue (ours adds 41)


def sp_mock(a, G, remove_bg=True, add=True):
    """the star power frame (full 2560 x 1080): our blue fill and our top glow taken out, the lines moved, WoR's glows in"""
    a = a.copy()
    c = a[:420, X0:X0 + 1920]
    ymin, ymax = int(TOP_Y * U) + 6, int(BOT_Y * U) - 3
    if remove_bg:
        blue = np.array([0, 0, wv.SP_BG_RGB[2] * wv.SP_BG_A - SP_BLUE_KEEP])                # keep a faint blue
        dark = (c[ymin:ymax].max(2) - c[ymin:ymax, :, 2] <= 12) & (c[ymin:ymax, :, 2] < 120)
        c[ymin:ymax] = np.where(dark[..., None], np.clip(c[ymin:ymax] - blue, 0, 255), c[ymin:ymax])
    xg = int(390 * U)                                                    # the vocal panel (x < 388) hides the glow
    c[:, xg:] = np.clip(c[:, xg:] - our_sp_glow_layer()[:, xg:], 0, 255)
    a = shift_lines(a)
    if add:
        c = a[:420, X0:X0 + 1920]
        xs = (np.arange(1920) + 0.5) / U
        ys = (np.arange(420) + 0.5) / U
        top = np.stack([np.interp(ys, np.arange(280) + 0.5, G['Tv'][:, k], left=0, right=0) for k in range(3)], 1)
        top[(ys < 40) | (ys > 100)] = 0
        ex = np.interp(xs, np.arange(1280) + 0.5, G['Ex'])
        c += top[:, None, :] * ex[None, :, None]
        low = np.stack([np.interp(ys, np.arange(280) + 0.5, G['Lv'][:, k], left=0, right=0) for k in range(3)], 1)
        low[ys < 200] = 0
        el = np.interp(xs, np.arange(1280) + 0.5, G['El'])
        c += low[:, None, :] * el[None, :, None]
        a[:420, X0:X0 + 1920] = np.clip(c, 0, 255)
    return a


# ------------------------------------------------------------------------------------------------------------- sheet
def line_rows(lum, s, lo=(50, 80), hi=(150, 182)):
    """the bright rows (units, sub-pixel) of the two lines from a column-median luminance by row"""
    out = []
    for a, b in (lo, hi):
        seg = lum[int(a * s):int(b * s)]
        i = int(seg.argmax())
        p, q, r = seg[i - 1], seg[i], seg[i + 1]
        out.append((int(a * s) + i + 0.5 + 0.5 * (p - r) / (p - 2 * q + r)) / s)
    return out


def best_wor_notes_frame(W):
    """a WoR frame with a good row of notes over the darkest background"""
    best = None
    for i in range(40, 580):
        a = np.asarray(W[i]).astype(int)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        y = (r > 170) & (g > 150) & (b < 110) & (r - b > 110)
        lab, n = ndimage.label(y[72:162, 420:])
        if n < 7:
            continue
        bg = a[75:160, 430:1000].mean()
        if best is None or bg < best[0]:
            best = (bg, i)
    return best[1]


def table(rows, fonts=(18,)):
    return rows


def tile_text(lines, w=1280, size=18, fill=(230, 230, 230), bold_first=False):
    import textwrap
    f, fb = lab_font(size), lab_font(size + 2)
    rows = []
    for k, t in enumerate(lines):
        for piece in textwrap.wrap(t, width=int((w - 14) / (size * 0.54)), subsequent_indent='     ') or ['']:
            rows.append((k, piece))
    im = Image.new('RGB', (w, int(len(rows) * (size + 7) + 10)), (24, 24, 24))
    d = ImageDraw.Draw(im)
    for n, (k, piece) in enumerate(rows):
        head = bold_first and k == 0
        d.text((6, 5 + n * (size + 7)), piece, fill=(255, 255, 255) if head else fill, font=fb if head else f)
    return im


def stack(parts, w=1280, gap=6):
    h = sum(p.height + gap for p in parts)
    s = Image.new('RGB', (w, h), (24, 24, 24))
    y = 0
    for p in parts:
        s.paste(p, (0, y))
        y += p.height + gap
    return s


def main():
    W = wor_all()
    lines = []
    # ---- notes + lines (A, B)
    N = notes_mock(W)
    wt, po = N['wt'], N['po']
    sel = np.abs(Q) <= 10
    ts = (96, 98, 100, 102, 104, 106, 110, 116, 120)
    R = {k: redraw_frames(N['texf'][k], ts) for k in ('wor', 'kept')}
    stats = {}
    for k in R:
        fr = [R[k][t][:420, X0:X0 + 1920] for t in ts]
        pr, n = note_profiles(fr, 1.5)
        pe, _ = end_profile(fr, 1.5)
        stats[k] = (pr, pe)
    fw = lambda p: float(((p - p.min()) > (p.max() - p.min()) / 2).sum() * 0.5)  # noqa: E731
    wi = best_wor_notes_frame(W)
    t_o = 102
    x0u, x1u, y0u, y1u = 392, 1032, 50, 215
    img_wor = label(wor_crop(W[wi], x0u, y0u, x1u, y1u, 2), f'WoR full band ({wi / 2:.0f} s)')
    img_ours = label(crop_units(ours(t_o), x0u, y0u, x1u, y1u, 2), f'ours 2.11 (run frame t{t_o})')
    img_m1 = label(crop_units(R['wor'][t_o], x0u, y0u, x1u, y1u, 2), 'MOCK: lines moved down, notes as WoR (ends as WoR: 4 units wide)')
    img_m2 = label(crop_units(R['kept'][t_o], x0u, y0u, x1u, y1u, 2), 'MOCK, ends kept thin (as 2.11: 1.6 units, dimmer)')
    lw = line_rows(np.median(np.asarray(W[40:580:4]).astype(float), 0)[:, 700:1270].mean(2).mean(1), 1)
    lo = line_rows(np.median([ours(t)[:420, X0:X0 + 1920] for t in range(90, 181, 6)], 0)[:, 1000:1800].mean(2).mean(1), 1.5)
    lm = line_rows(np.median([R['wor'][t][:420, X0:X0 + 1920] for t in ts], 0)[:, 1000:1800].mean(2).mean(1), 1.5)
    sp_wor = peak_spacing(wt)
    txtA = ['A  Lines + notes (positions, stroke, colour): measured on the same frames, same method',
            f'bright rows (units): WoR {lw[0]:.1f} / {lw[1]:.1f}    2.11 {lo[0]:.1f} / {lo[1]:.1f}    MOCK {lm[0]:.1f} / {lm[1]:.1f}'
            f'      (shift: top {WOR_TOP - TOP_Y:+.1f}, bottom {WOR_BOT - BOT_Y:+.1f})',
            f'note edge-to-edge spacing: WoR {sp_wor:.2f}    2.11 {peak_spacing(po):.2f}    MOCK {peak_spacing(stats["wor"][0]):.2f}'
            f'      (old mocks drew notes 15% shorter than the game: sprite height x{QK})',
            f'note peak colour (R,G,B): WoR {tuple(int(v) for v in wt.max(0))}    2.11 {tuple(int(v) for v in po.max(0))}    '
            f'MOCK {tuple(int(v) for v in stats["wor"][0].max(0))}    profile rmse vs WoR: 2.11 {np.sqrt(((po[sel] - wt[sel]) ** 2).mean()):.0f}  '
            f'MOCK {np.sqrt(((stats["wor"][0][sel] - wt[sel]) ** 2).mean()):.0f}',
            f'end walls (FWHM, units / brightness vs top wall): WoR {fw(N["we"]):.1f} / 0.99    2.11 {fw(N["oe"]):.1f} / {N["hp_o"]:.2f}    '
            f'MOCK ends-as-WoR {fw(stats["wor"][1]):.1f}    MOCK ends-kept {fw(stats["kept"][1]):.1f}  (the video may soften WoR\'s ends: your call)']
    secA = stack([tile_text(txtA, bold_first=True, size=17), img_wor, img_ours, img_m1, img_m2])
    # ---- spoken words (C)
    rowsC = []
    wy = lambda idx, x0, x1: label(wor_crop(W[idx], x0, 150, x1, 185, 3), '')  # noqa: E731
    x0s, x1s = 0, 420
    rowsC.append(label(wor_crop(W[120], 0, 148, 400, 188, 3), 'WoR sung (60 s)'))
    mo, _ = spoken_ours('t180', (255, 226, 20))
    o, m_y, bs = spoken_mock('t180', BAR_RGB['yellow'])
    xs0, xs1 = int(min(b[0] for b in bs) - 30), int(max(b[1] for b in bs) + 30)
    rowsC.append(label(mo.crop((xs0, 215, xs1, 265)).resize(((xs1 - xs0) * 2, 100), Image.LANCZOS), '2.11 design, sung'))
    rowsC.append(label(m_y.crop((xs0, 215, xs1, 265)).resize(((xs1 - xs0) * 2, 100), Image.LANCZOS), 'MOCK, sung: bumps touch, caps 6.6, bar 6.9 tall'))
    rowsC.append(label(wor_crop(W[208], 20, 148, 420, 188, 3), 'WoR sung in star power (104 s)'))
    mo2, _ = spoken_ours('t180', (40, 220, 255))
    _, m_c, _ = spoken_mock('t180', BAR_RGB['cyan'])
    rowsC.append(label(mo2.crop((xs0, 215, xs1, 265)).resize(((xs1 - xs0) * 2, 100), Image.LANCZOS), '2.11 design, sung in star power'))
    rowsC.append(label(m_c.crop((xs0, 215, xs1, 265)).resize(((xs1 - xs0) * 2, 100), Image.LANCZOS), 'MOCK, sung in star power (WoR bar 18,201,212)'))
    o3, m_n, bs3 = spoken_mock('t178')
    cx0, cx1 = int(bs3[0][0]) - 30, int(bs3[-1][1]) + 30
    rowsC.append(label(m_n.crop((cx0, 215, cx1, 265)).resize(((cx1 - cx0) * 2, 100), Image.LANCZOS), 'MOCK, coming (not sung yet): "Thank you ve-ry much"'))
    gaps = [(bs3[k + 1][0] - bs3[k][1]) / U for k in range(len(bs3) - 1)]
    txtC = ['C  Spoken words: bumps touch in a V (WoR: closest bases touch, no 8-unit gap), caps 6.6 wide (was 5.0), height 10.9 (was 11.2),',
            f'   sung bar 6.9 tall (was 4.6) centred 0.5 above the line, starting 3 units inside the flat top; gaps between bases in the mock: '
            f'{", ".join(f"{g:.1f}" for g in gaps)} units (2.11: >= 8)']
    rowsC = [r if r.width <= 1280 else r.resize((1280, int(r.height * 1280 / r.width)), Image.LANCZOS) for r in rowsC]
    secC = stack([tile_text(txtC, bold_first=True, size=17)] + rowsC)
    # ---- star power (D)
    G = wor_glows(W)
    sp_t = (108, 110, 136, 138, 164, 166)
    ns_t = (96, 100, 104, 116, 120, 124, 144, 150, 156)
    M = {t: sp_mock(ours(t), G) for t in sp_t}
    cm = lambda fr: np.median([f[:420, X0:X0 + 1920] for f in fr], 0)  # noqa: E731
    o_sp, o_ns = cm([ours(t) for t in sp_t]), cm([ours(t) for t in ns_t])
    m_sp = cm([M[t] for t in sp_t])
    Dw = G['Tv']
    Do = (o_sp - o_ns)[:, 750:1500].mean(1)
    Dm = (m_sp - o_ns)[:, 750:1500].mean(1)

    def at(p, s, y):
        return [np.interp(y, (np.arange(len(p)) + 0.5) / s, p[:, k]) for k in range(3)]
    f3 = lambda v: '%3d,%3d,%3d' % tuple(int(x) for x in v)  # noqa: E731
    ysA = (44, 48, 52, 56, 60)
    txtD = ['D  Star power: the top glow aqua-white and wider, from the panel edge to the right edge; a 2nd glow under the lyrics; a much fainter blue fill',
            'glow added over the non-star-power frames, by video row above the line (R,G,B)   ' + '   '.join(f'y{y}' for y in ysA),
            '  WoR  ' + '  '.join(f3(at(Dw, 1, y)) for y in ysA),
            '  2.11 ' + '  '.join(f3(at(Do, 1.5, y)) for y in ysA),
            '  MOCK ' + '  '.join(f3(at(Dm, 1.5, y)) for y in ysA)]
    Ex_o = (o_sp - o_ns)[int(56 * U):int(60 * U), :, 1].mean(0)
    Ex_m = (m_sp - o_ns)[int(56 * U):int(60 * U), :, 1].mean(0)
    xsE = (360, 440, 600, 800, 1000, 1120, 1200, 1240)
    ex = lambda arr, s, x: float(np.mean(arr[int((x - 20) * s):int((x + 20) * s)]))  # noqa: E731
    Sw = np.asarray(W[G['sp']]).astype(float).mean(0)
    Nw = np.asarray(W[G['ns']]).astype(float).mean(0)
    Ew = (Sw - Nw)[56:60, :, 1].mean(0)
    txtD += ['top glow along the line (G, rows 56..60) at x = ' + ', '.join(str(x) for x in xsE),
             '  WoR  ' + ', '.join(f'{ex(Ew, 1, x):4.0f}' for x in xsE),
             '  2.11 ' + ', '.join(f'{ex(Ex_o, 1.5, x):4.0f}' for x in xsE),
             '  MOCK ' + ', '.join(f'{ex(Ex_m, 1.5, x):4.0f}' for x in xsE)]
    d_o = (o_sp - o_ns)[int(204 * U):int(212 * U), :, 1].mean(0)
    d_m = (m_sp - o_ns)[int(204 * U):int(212 * U), :, 1].mean(0)
    d_w = (Sw - Nw)[204:212, :, 1].mean(0)
    txtD += ['glow under the lyrics (G, rows 204..212) at x = ' + ', '.join(str(x) for x in xsE),
             '  WoR  ' + ', '.join(f'{ex(d_w, 1, x):4.0f}' for x in xsE),
             '  2.11 ' + ', '.join(f'{ex(d_o, 1.5, x):4.0f}' for x in xsE),
             '  MOCK ' + ', '.join(f'{ex(d_m, 1.5, x):4.0f}' for x in xsE)]
    inside = lambda idx: np.median([np.median(np.asarray(W[k]).astype(float)[85:150, 450:1270].reshape(-1, 3), 0) for k in idx], 0)  # noqa: E731
    sp_in, ns_in = inside(G['sp']), inside(list(range(40, 580, 2)))
    txtD += ["blue fill: the colour inside WoR's strip (median RGB, x 450..1270, y 85..150): in star power "
             f'{tuple(int(round(v)) for v in sp_in)} over 62 frames (104 s {tuple(int(round(v)) for v in inside(range(206, 216)))}, '
             f'147 s {tuple(int(round(v)) for v in inside(range(290, 304)))}, 228 s {tuple(int(round(v)) for v in inside(range(436, 458)))}) against '
             f"{tuple(int(round(v)) for v in ns_in)} overall: a faint blue, median +8 and +3..36 with the venue, against our fixed +41 (0,0,63 at 0.65; 2.09 took it from one older frame, m073)"]
    spw = label(Image.fromarray(np.asarray(W[208])[30:235]), 'WoR full band, star power (104 s); the venue shows through the strip', 18)
    spo = label(crop_units(ours(138), 0, 30, 1280, 235, 1), 'ours 2.11, star power (t138): blue fill, thin cyan glow only on the top line', 18)
    spm = label(crop_units(M[138], 0, 30, 1280, 235, 1), 'MOCK: fainter blue fill (0,0,9), WoR\'s aqua-white top glow, the glow under the lyrics (lines moved; left of x 388 the panel is untouched)', 18)
    secD = stack([tile_text(txtD, bold_first=True, size=16), spw, spo, spm])

    head = tile_text(['mock_vocal_wor_v2: the vocal HUD against WoR\'s full-band footage (WOR Full Band.mp4, 720p = 1 px a unit), drawn over the real 2.11 run (1.5 px a unit)',
                      'everything below is measured the same way on WoR, on 2.11 and on the mock; nothing is built yet'], size=20, bold_first=True)
    props = tile_text([
        'PROPOSED (each item is a constant or a texture in the build)',
        '1. Lines: top 3.3 units lower, bottom 2.3 lower (the arrowheads move with them).',
        f'2. Notes: edges {peak_spacing(wt):.1f} apart (now {peak_spacing(po):.1f}), WoR\'s golden colour and wider warm glow, drawn from WoR\'s measured cross-section into the same 32-row textures (no pak growth).',
        '3. Note ends: WoR\'s end walls are as thick as the top / bottom ones (4.5 units). Two mocks: ends as WoR, or ends kept thin (2.11, as you asked before). Your call.',
        '4. Spoken words: bumps touch in a V instead of keeping 8 units of line, caps 6.6 wide, height 10.9, the sung bar 6.9 tall (yellow 247,236,34, star power 18,201,212).',
        '5. Star power: aqua-white top glow from the panel edge fading out by the right edge of the 16:9 area, a second glow under the lyrics, and the blue fill 5x fainter (0,0,9 instead of 0,0,41; see D).',
        'Calibration note: the earlier note mocks drew the notes 15% shorter than the game does (mock 9.1 vs game 10.6 between the walls); this mock is calibrated on the 2.11 run, so it is the one to trust.'],
        size=17, bold_first=True)
    parts = [head, props, secA, secC, secD]
    sheet = stack(parts, 1280, 14)
    sheet.save(OUT)
    print(os.path.abspath(OUT), sheet.size)
    for t in lines + txtA + txtC + txtD:
        print(t)


if __name__ == '__main__':
    main()
