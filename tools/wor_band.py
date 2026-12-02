"""Band score group (user 2026-10-22, items 9-11): in every band layout the WT+ band meter (dial, lanes, instrument
icons: the "huge guitar") is replaced by the quickplay score group (wor_1g.band_meter without its tubes), at the top
right like WoR's band HUD (lower, under the vocal highway, when the layout has a vocalist), plus WoR's band
multiplier bulb (uidesc_star_meter band_multiplier: band_HUD_multiplier_bulb with a nixie digit
band_HUD_multiplier_<n> and an "x"), growing out of the score group (plugin 1.40) when it appears and (1.57) on
every multiplier change. Hidden at x1 again (user 2026-10-27; it was shown at x1 for testing on 10-26).

The DE's HUD_attach_widget_band_meter drives the band score, streak, star meter and band star power on this desc like
on the 1-player one; every WT+ band meter prop we don't show (needle, lanes, instrument icons, multiplier text) lands
on a hidden stand-in. Our wrapper of that script adds a semultipliernixie widget on band1_multiplier (values 1-4, x2
in star power: 2 / 4 / 6 / 8) writing the bulb texture (blank only until the widget's first write).
"""
import copy
import os

import paths
from desc_gen import E, desc

NAME = 'wor_band_score_ghwor'
ROOT_ID = 'band_score_wor'
WOR_ZIG = os.path.join(paths.WOR_EXTRACT, 'z_in_game_png2')
BULB_SRC = os.path.join(WOR_ZIG, 'band_HUD_multiplier_bulb.png')
DIGIT_SRC = {n: os.path.join(WOR_ZIG, f'band_HUD_multiplier_{w}.png')
             for n, w in ((1, 'one'), (2, 'two'), (3, 'three'), (4, 'four'), (6, 'six'), (8, 'eight'))}
BULB_TEX = {n: f'WoR_HUD_bandbulb_{n}' for n in DIGIT_SRC}
BULB_ID = 'band_bulb'
# WoR's bulb (uidesc_star_meter band_multiplier): 128 px art; the digit (64 px, scale 0.8) and band_HUD_bulb_x (32 px,
# scale 0.9) centred at these points of it, both at rot_angle -10 (user 2026-10-26, mock docs/mocks/mock_vocals_v4.jpg)
DIGIT_C, DIGIT_S = (64 - 23.7687, 64 - 23.9484), 0.8
X_C, X_S = (64 - 33.3245, 64 - 3.69682), 0.9
X_SRC = os.path.join(WOR_ZIG, 'band_HUD_bulb_x.png')
TILT = 10.0                              # degrees counter-clockwise on screen (WoR's rot_angle -10)
# the popup's orange flash: band_HUD_multiplier_bulb_Glow01, Add, rgba 255,128,0 (alpha driven by the plugin)
GLOW_TEX, GLOW_SRC = 'WoR_HUD_bandbulb_glow', os.path.join(WOR_ZIG, 'band_HUD_multiplier_bulb_Glow01.png')
GLOW_ID = 'band_bulb_glow'
# the popup (WoR HUD_setup_band_mult_animation): from its spot + (118, 32) in the score frame at scale 0.5, 0.3 s
# (the score frame's units are wor_1g.K0 canvas units)
POPUP_FROM = (118.0 * 0.775 / 1.35, 32.0 * 0.775 / 1.35)
POPUP_SCALE, POPUP_TIME = 0.5, 0.3
TEST_CYCLE = (1, 2, 3, 4, 2, 4, 6, 8)   # x1..x4, then star power x2..x8 (every 2 s, tests/capture_band.py --bulb-cycle)
# placement on the 1-player canvas (the score group's own coordinates): the bulb left of the score box
BULB_C = (-140.0, -6.0)                  # from wor_1g.SCORE_C
BULB_D = 84.0                            # drawn size of the 128 px bulb
# the group's offset from its 1-player spot (score box centre wor_1g.SCORE_C ~ (1056, 581)) to WoR's band spot, top
# right (user's WoR frames 2026-10-22: ~(1047, 187) without vocals, ~(1019, 257) under the vocal highway)
OFFSET = {False: (-9.0, -394.0), True: (-37.0 + 130.0, -324.0 - 50.0)}
# with a vocalist: 50 lower (user 2026-10-27, WoR full band video: the box sits under the vocal highway's lyric row;
# ours overlapped the lyrics, box top canvas ~198 vs WoR's ~248)
VOCAL_DY = 50.0
# vocal layouts (capture 2026-10-22): moved to the right edge like the 2-player spot, and up to just under the lyrics
# line (the 3g1v override of the first capture had it on the lyrics)
# hud_3g1v (3 instruments, 4-player band): measured on the bot capture 2026-10-22 the group sat ~130 px left of the
# 2-player spot and ~87 px below the vocal highway's bottom (y 135); moved to the right edge, top just under it
# hud_3g1v (user 2026-12-02, mock B docs/mocks/mock_wor_check_v1_b_score_star.png): the whole group 13 left (WoR's
# box left edge at canvas x 932 in the 4-player band, ours 945)
OFFSET_BY_CONFIG = {'hud_3g1v': (OFFSET[True][0] - 13.0, OFFSET[True][1])}
# the rating star (same mock): WoR's band star is 60 px tall on 720p, ours 67: 0.9x about its centre, in every layout
# that shows this group (1v and the band layouts; the 1-player guitar group keeps its own star)
STAR_BAND_K = 0.9
STAR_IDS = ('band_hud_star_frame', 'star_bg', 'band_hud_star_overlay', 'band_HUD_gold_star_glow', 'star_meter_num',
            'star_shine', 'star_shine2', 'star_flame')
# ... and in hud_3g1v on WoR's centre (1137, 264): after the 13 shift ours sat at (1140.1, 265.6). Its own copy of
# the group (same ids and props), used by that layout only
NAME_3G1V = 'wor_band_score_3g1v_ghwor'
STAR_D_3G1V = (-3.1, -1.6)
# The box art's star socket (2026-12-02, user on run 034326: "you misaligned the star counter group in the score
# meter"): WoR_HUD_score_box (a filled socket) and WoR_HUD_score_front (its rim, lifted pale by _score_front_edit)
# carry a socket the 1.0 star covered; with the star at 0.9x its rim showed below and right as a pale ghost. These
# layouts get their own copies of both textures with the socket warped like the star (0.9x about the star centre, +
# the nudge): the socket is every texel column >= a split, per row; outside the box's rows the whole row. Splits read
# off the art (where each row stops matching the box's own profile): the box ends at 340/341 in its strips; the
# back's socket starts at 328 between the box's two strips; the front's lower-left leg joins the bottom rim from 324
# (rows 88..92), its white top line (85..87) stays with the box up to 330 (taken with the leg it stood up as a nub).
SOCKET_SPLITS = {'box': ((34, 74, 341), (75, 80, 328), (81, 89, 341)),
                 'front': ((34, 84, 340), (85, 87, 330), (88, 92, 324))}
SOCKET_OUT = 300                                      # rows outside the box: the socket from here on
SOCKET_SRC = {'box': 'band_HUD_star_score_meter', 'front': 'band_HUD_star_score_meter_front'}
SOCKET_BASE = {'box': 'WoR_HUD_score_box', 'front': 'WoR_HUD_score_front'}
SOCKET_TAG = {NAME: ('band', (0.0, 0.0)), NAME_3G1V: ('band3', STAR_D_3G1V)}


def socket_name(part, desc_name):
    return f'{SOCKET_BASE[part]}_{SOCKET_TAG[desc_name][0]}'


TUBE_IDS =('lights_bg', 'red_light', 'yellow_light', 'green_light')
WTPLUS_PROPS = ['multiplier_text', 'band_mult_text'] + [
    f'band_HUD_{k}' for p in range(1, 5) for k in (
        f'p{p}_mask_dims', f'p{p}_fill_rgba', f'instrument_p{p}_texture', f'instrument_p{p}_alpha',
        f'instrument_p{p}_rgba', f'instrument_glow_p{p}_texture', f'instrument_glow_p{p}_alpha',
        f'instrument_glow_p{p}_rgba')]


def _bulb(n):
    from PIL import Image
    out = Image.open(BULB_SRC).convert('RGBA')
    for src, c, s in ((DIGIT_SRC[n], DIGIT_C, 64 * DIGIT_S), (X_SRC, X_C, 32 * X_S)):
        im = Image.open(src).convert('RGBA').resize((round(s), round(s)), Image.LANCZOS)
        im = im.rotate(TILT, Image.BICUBIC, expand=True)
        out.alpha_composite(im, (round(c[0] - im.width / 2), round(c[1] - im.height / 2)))
    return out


def _glow():
    from PIL import Image
    im = Image.open(GLOW_SRC).convert('RGBA')
    r, g, b, a = im.split()
    lum = Image.merge('RGB', (r, g, b)).convert('L')
    return Image.merge('RGBA', (lum, lum.point(lambda v: v // 2), lum.point(lambda v: 0), a))


def _edited_art(part):
    """The shipped box texture (WoR's png + wor_1g.ART_EDITS) as straight RGBA float."""
    import shutil
    import tempfile
    import numpy as np
    from PIL import Image
    import wor_1g
    d = tempfile.mkdtemp()
    try:
        p = os.path.join(d, SOCKET_BASE[part] + '.png')
        shutil.copy(os.path.join(WOR_ZIG, SOCKET_SRC[part] + '.png'), p)
        wor_1g.ART_EDITS[SOCKET_BASE[part]](p)
        return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
    finally:
        shutil.rmtree(d, True)


def _socket_fit(a, elem, centre, k, d, splits):
    """a: the box texture (straight RGBA float), elem: its sprite (centred, pos / scale / dims); the socket (columns >=
    the row's split) k x about centre then + d (canvas units), the box running on from its split to the warped one,
    composited over (premultiplied)."""
    import cv2
    import numpy as np
    h, w = a.shape[:2]
    kx, ky = elem.scale[0] * elem.dims[0] / w, elem.scale[1] * elem.dims[1] / h
    split = np.full(h, SOCKET_OUT)
    for r0, r1, s in splits:
        split[r0:r1 + 1] = s
    m = (np.arange(w)[None, :] >= split[:, None]).astype(np.float32)[..., None]
    prem = a.copy()
    prem[..., :3] *= a[..., 3:4] / 255.0
    cu = w / 2 + (centre[0] - elem.pos[0]) / kx - 0.5            # cv2's pixel-centre coordinates
    cv = h / 2 + (centre[1] - elem.pos[1]) / ky - 0.5
    du, dv = d[0] / kx, d[1] / ky
    M = np.float32([[k, 0, cu * (1 - k) + du], [0, k, cv * (1 - k) + dv]])
    sock = cv2.warpAffine(prem * m, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    base = prem * (1 - m)
    for r in range(h):
        s = split[r]
        e = int(np.ceil(cu + k * (s - cu) + du))                  # where the row's split lands after the warp
        if s != SOCKET_OUT and e > s:
            base[r, s:e + 1] = prem[r, s - 1]
    out = sock + base * (1 - sock[..., 3:4] / 255.0)
    rgb = np.where(out[..., 3:4] > 0, out[..., :3] / np.maximum(out[..., 3:4], 1e-6) * 255.0, 0)
    return np.concatenate([rgb, out[..., 3:4]], -1).clip(0, 255)


def socket_textures():
    """{name: PIL image}: the box and front with the socket fitted to the band star, per band score desc."""
    import numpy as np
    from PIL import Image
    import desc_gen, wor_1g
    wor_1g.all_descs()
    meter = desc_gen.ROOTS['wor_band_meter_1g_ghwor']
    centre = star_centre(meter)
    elems = {'box': next(c for c in meter.children if c.local_id == 'score_back'),
             'front': next(c for c in meter.children if c.local_id == 'score_front')}
    art = {part: _edited_art(part) for part in SOCKET_BASE}
    out = {}
    for desc_name, (tag, d) in SOCKET_TAG.items():
        for part in SOCKET_BASE:
            a = _socket_fit(art[part], elems[part], centre, STAR_BAND_K, d, SOCKET_SPLITS[part])
            out[socket_name(part, desc_name)] = Image.fromarray((a + 0.5).astype(np.uint8), 'RGBA')
    return out


def textures():
    out = {BULB_TEX[n]: _bulb(n) for n in DIGIT_SRC}
    out[GLOW_TEX] = _glow()
    out.update(socket_textures())
    return out


def sources():
    out = {BULB_TEX[n]: {'src': BULB_SRC, 'digit': DIGIT_SRC[n], 'x': X_SRC, 'tilt': TILT, 'box': None, 'flip': False}
           for n in DIGIT_SRC}
    out[GLOW_TEX] = {'src': GLOW_SRC, 'rgb': [255, 128, 0], 'box': None, 'flip': False}
    for desc_name, (tag, d) in SOCKET_TAG.items():
        for part in SOCKET_BASE:
            out[socket_name(part, desc_name)] = {
                'src': os.path.join(WOR_ZIG, SOCKET_SRC[part] + '.png'), 'edit': SOCKET_BASE[part], 'box': None,
                'flip': False, 'socket': {'k': STAR_BAND_K, 'd': list(d), 'splits': [list(s) for s in SOCKET_SPLITS[part]]}}
    return out


def _is_tube(lid):
    return lid.startswith(('sp_', 'rm_')) or 'void' in lid or lid in TUBE_IDS


def _ids(e, out):
    out.add(e.local_id)
    for c in e.children:
        _ids(c, out)
    return out


def _is_star(lid):
    return lid in STAR_IDS or lid.startswith('band_hud_star_overlay_os')     # + the overlay's outer shadow copies


def star_centre(meter):
    """The gold star's centre (canvas, the group's own coordinates): the star count's anchor without its nudge."""
    import wor_1g
    ov = next(c for c in meter.children if c.local_id == 'band_hud_star_overlay')
    k = wor_1g.SCORE_K * wor_1g.STAR_K
    return ov.pos[0] + (wor_1g.STAR_ART_C[0] - 64) * k, ov.pos[1] + (wor_1g.STAR_ART_C[1] - 64) * k


def _star_fit(meter, k, d):
    """Every star element k x about the star's centre, then moved by d (the sparks container stays centred on it:
    its (64, 64) is the star's centre)."""
    cx, cy = star_centre(meter)
    for c in meter.children:
        if not _is_star(c.local_id):
            continue
        o = 64.0 if c.local_id == 'star_flame' else 0.0
        c.pos = (cx + k * (c.pos[0] + o - cx) + d[0] - o, cy + k * (c.pos[1] + o - cy) + d[1] - o)
        if c.local_id != 'star_flame':
            c.scale = (c.scale[0] * k, c.scale[1] * k)


def score_desc(desc_name=NAME, star_d=(0.0, 0.0)):
    """The quickplay score group, no tubes, moved to the band spot, + the bulb; every band meter prop accepted."""
    import wor_1g, desc_gen
    wor_1g.all_descs()
    src = desc_gen.ROOTS['wor_band_meter_1g_ghwor']
    meter = copy.deepcopy(src)
    meter.children = [c for c in meter.children if not _is_tube(c.local_id)]
    # the DE's star meter (hudthemes 0x08b99cb3) scales the bar by progress x 1.0 with more than one player shown,
    # x 0.7 with one: the 1-player bar is authored for 0.7, so in band it overshot the box by 1 / 0.7 (user
    # 2026-10-22: "the star meter grows past the score group"); the band copy's bar is 0.7 as long
    for c in meter.children:
        if c.local_id == 'star_filler':
            c.dims = (c.dims[0] * 0.7, c.dims[1])
    _star_fit(meter, STAR_BAND_K, star_d)
    # the box art with its star socket fitted to this star (SOCKET_SPLITS); score_back's outer shadow copies too
    for c in meter.children:
        for part, base in SOCKET_BASE.items():
            if c.extra.get('texture') == base:
                c.extra['texture'] = socket_name(part, desc_name)
    sc = wor_1g.SCORE_C
    meter.children.append(E(BULB_ID, 'SpriteElement', pos=(sc[0] + BULB_C[0], sc[1] + BULB_C[1]), dims=(BULB_D, BULB_D),
                            just=(0, 0), z=8.0, texture='WoR_HUD_blank'))
    meter.children.append(E(GLOW_ID, 'SpriteElement', pos=(sc[0] + BULB_C[0], sc[1] + BULB_C[1]), dims=(BULB_D, BULB_D),
                            just=(0, 0), z=8.1, alpha=0.0, texture=GLOW_TEX, blend='Add'))
    root = E(ROOT_ID, 'ContainerElement', pos=(0, 0), dims=(1280, 720), just=(-1, -1), children=[meter])
    # the 1-player props, then the WT+ band meter's: any target we dropped (tube lights, segments) or never had (lanes,
    # icons, multiplier text) becomes a hidden stand-in
    props = [p for p in desc_gen.PROPS['wor_band_meter_1g_ghwor']] + [(n, n + '_sink', None) for n in WTPLUS_PROPS]
    have = _ids(root, set())
    sinks, out = [], []
    for name, target, field in props:
        f = field or _field_for(name)
        if target not in have:
            target = name + '_sink'
            if target not in have:
                sinks.append(E(target, 'TextBlockElement' if f == 'text' else 'SpriteElement', dims=(4, 4), alpha=0.0,
                               **({'font': wor_1g.SCORE_FONT, 'text': '0x00000000', 'shadow': False} if f == 'text'
                                  else {'texture': 'WoR_HUD_blank'})))
                have.add(target)
        out.append((name, target, f))
    out.append(('band_bulb_texture', BULB_ID, 'texture'))
    meter.children.append(E('band_sinks', 'ContainerElement', dims=(4, 4), alpha=0.0, children=sinks))
    aliases = desc_gen.ALIASES['wor_band_meter_1g_ghwor']
    return desc(desc_name, root, out, aliases)


def _field_for(prop):
    for suffix, f in (('_texture', 'texture'), ('_alpha', 'alpha'), ('_rgba', 'rgba'), ('_dims', 'dims'),
                      ('_text', 'text'), ('_scale', 'Scale')):
        if prop.endswith(suffix):
            return f
    raise ValueError(prop)


def descs():
    return [score_desc(), score_desc(NAME_3G1V, STAR_D_3G1V)]


def edit_layout(config, d):
    """Our band layouts: the band meter instance shows our score group, moved to the band spot (lower where a
    vocalist plays: every layout but hud_2g)."""
    import re
    import wor_versus as V
    ids = re.findall(r'StructQBKey local_id = (\S+)\s*\n(?:(?!local_id).)*?StructString desc = "band_meter_ghwor"', d, re.S)
    if not ids:
        return d
    lid = ids[0]
    name = NAME_3G1V if config == 'hud_3g1v' else NAME
    d = d.replace('StructString desc = "band_meter_ghwor"', f'StructString desc = "{name}"', 1)
    dx, dy = OFFSET_BY_CONFIG.get(config, OFFSET[config != 'hud_2g'])
    if config.endswith('v'):
        dy += VOCAL_DY
    a, b = V._element_bounds(d, lid)
    blk = d[a:b]
    m = re.search(r'StructFloatX2 Pos\s*\{\s*Floats \[([-\d.]+), ([-\d.]+)\]', blk)
    x, y = float(m.group(1)) + dx, float(m.group(2)) + dy
    blk = blk[:m.start()] + f'StructFloatX2 Pos\n{{\n\tFloats [{x:.5f}, {y:.5f}]' + blk[m.end():]
    return d[:a] + blk + d[b:]


def int_bits_float(n):
    """The float whose bit pattern is the int n (a denormal for small n)."""
    import struct
    return struct.unpack('<f', struct.pack('<I', n))[0]


def _streak_widget(ind, obj, value, lo):
    """A conditional widget: the DE's streak value (value, of obj if given) -> our streak_alpha, 1 from lo on.

    CScreenElementConditionalFloatObserver (vtable 0xa11f00: setup 0x477930 stores value_range at +0x1c / +0x20,
    update 0x4778b0) reads its input's 4 bytes AS A FLOAT (movss) and outputs a STEP: 1.0 when lo <= v <= hi (compared
    as doubles), else 0. The streaks are ints, so a streak of n arrives as the denormal with n's bit pattern (positive
    ints keep their order as floats; no MXCSR write in the exe, so no DAZ). The 2026-11-07 range [10, 1e6] never lit
    (10 as an int = 1.4e-44). The 2026-11-07 late range [bits(lo - 1), bits(lo)] came from reading 0x478100 as this
    class's update; that is CScreenElementRGBALerpObserver's (the vtables hold 4 slots, 0xa11f00 + 8 * 4 is the next
    class's), and the window lit only at lo - 1 and lo. Now [bits(lo), 1e30]: every streak from lo on is a denormal
    below 1e30 (2026-11-08).
    """
    i2, i3 = ind + '\t', ind + '\t\t'
    lo_n = int(lo)
    return (f'{ind}:i $AttachHudWidget$:s{{\n'
            f'{i2}:i $Input$ = :s{{\n'
            + (f'{i3}:i {obj}\n' if obj else '') +
            f'{i3}:i $value$ = ${value}$\n'
            f'{i2}:i :s}}\n'
            f'{i2}:i $output$ = :s{{\n'
            f'{i3}:i $type$ = $screenelementconditionalfloat$\n'
            f'{i3}:i $desc_id$ = %GLOBAL%$WoR_HUD_bm_id$\n'
            f'{i3}:i $property$ = $streak_alpha$\n'
            f'{i3}:i $value_range$ = :a{{%f({int_bits_float(lo_n)!r})%f(1e30):a}}\n'
            f'{i2}:i :s}}\n'
            f'{ind}:i :s}}\n')


# the DE's HUD_attach_widget_band_meter, wrapped (plugin swap with _orig): on our score group, the bulb texture by
# the band multiplier
SCRIPTS = (
    'Script WoR_HUD_HUD_attach_widget_band_meter [\n'
    '\t:i $WoR_HUD_HUD_attach_widget_band_meter_orig$ isNull\n'
    '\t:i if $GotParam$$parent$\n'
    '\t\t:i if $ResolveScreenElementID$$id$ = %GLOBAL%$parent$$param$ = $WoR_HUD_bm_id$\n'
    # the note streak from 10 on (user 2026-11-06/07): the DE's own streak value (as its streak_number_text widget:
    # player1_status note_streak alone, x10 for a vocalist; band1_streak in a band) through a conditional widget into
    # our streak_alpha (wor_1g: the streak container, hidden by default)
    # (literal ranges only: the first build put a variable in the value_range array and the 4-player band hung at HUD
    # setup, 2026-11-07)
    '\t\t\t:i $printf$%s("WoR_HUD: streak widget, players %n")$n$ = (~$current_num_players$)\n'
    '\t\t\t:i if (~$current_num_players$ = %i(1))\n'
    '\t\t\t\t:i $getplayerinfo$%i(1)$part$\n'
    '\t\t\t\t:i if (%GLOBAL%$part$ = $Vocals$)\n'
    + _streak_widget('\t\t\t\t\t', '$object$ = $player1_status$', 'note_streak', 100.0) +
    '\t\t\t\t:i else \n'
    + _streak_widget('\t\t\t\t\t', '$object$ = $player1_status$', 'note_streak', 10.0) +
    '\t\t\t\t:i endif\n'
    '\t\t\t:i else \n'
    + _streak_widget('\t\t\t\t', None, 'band1_streak', 10.0) +
    '\t\t\t:i endif\n'
    '\t\t\t:i $printf$%s("WoR_HUD: streak widget attached")\n'
    f'\t\t\t:i if $ScreenElementExists$$id$ = :s{{%GLOBAL%$WoR_HUD_bm_id$$child$ = ${ROOT_ID}$:s}}\n'
    '\t\t\t\t:i $AttachHudWidget$:s{\n'
    '\t\t\t\t\t:i $Input$ = :s{\n'
    '\t\t\t\t\t\t:i $value$ = $band1_multiplier$\n'
    '\t\t\t\t\t:i :s}\n'
    '\t\t\t\t\t:i $output$ = :s{\n'
    '\t\t\t\t\t\t:i $type$ = $semultipliernixie$\n'
    '\t\t\t\t\t\t:i $desc_id$ = %GLOBAL%$WoR_HUD_bm_id$\n'
    '\t\t\t\t\t\t:i $property$ = $band_bulb_texture$\n'
    '\t\t\t\t\t\t:i $player$ = %i(1)\n'
    f'\t\t\t\t\t\t:i $textures$ = :a{{$WoR_HUD_blank${"".join(f"${BULB_TEX[n]}$" for n in (2, 3, 4))}:a}}\n'
    f'\t\t\t\t\t\t:i $sp_textures$ = :a{{{"".join(f"${BULB_TEX[n]}$" for n in (2, 4, 6, 8))}:a}}\n'
    '\t\t\t\t\t:i :s}\n'
    '\t\t\t\t:i :s}\n'
    # test harness (tests/capture_band.py --bulb-cycle): every bulb in turn, each with its popup
    '\t\t\t\t:i $[e5eb89ff]$$section$ = %s("WoR_HUD")$key$ = %s("TestBulbCycle")$default$ = %i(0)\n'
    '\t\t\t\t:i if (%GLOBAL%$value$ = %i(1))\n'
    '\t\t\t\t\t:i $spawnscriptnow$$WoR_HUD_test_bulb_cycle$$params$ = :s{$id$ = %GLOBAL%$WoR_HUD_bm_id$:s}\n'
    '\t\t\t\t:i endif\n'
    '\t\t\t:i endif\n'
    '\t\t:i endif\n'
    '\t:i endif\n'
    '\t:i endfunction\n]\n\n'
    'Script WoR_HUD_test_bulb_cycle [\n'
    f'\t:i $textures$ = :a{{{"".join(f"${BULB_TEX[n]}$" for n in TEST_CYCLE)}:a}}\n'
    '\t:i $printf$%s("WoR_HUD: test bulb cycle on")\n'
    '\t:i $wait$%f(5.0)$seconds$\n'
    '\t:i while \n'
    '\t\t:i $i$ = %i(0)\n'
    '\t\t:i while \n'
    '\t\t\t:i if NOT $ScreenElementExists$$id$ = %GLOBAL%$id$\n'
    '\t\t\t\t:i return\n'
    '\t\t\t:i endif\n'
    '\t\t\t:i %GLOBAL%$id$.$se_setprops$$band_bulb_texture$ = (%GLOBAL%$textures$:a{%GLOBAL%$i$:a})\n'
    '\t\t\t:i $wait$%f(2.0)$seconds$\n'
    '\t\t\t:i %GLOBAL%$i$ = (%GLOBAL%$i$ + %i(1))\n'
    f'\t\t:i loop_to %i({len(TEST_CYCLE)})\n'
    '\t:i loop_to \n'
    '\t:i endfunction\n]\n\n'
    'Script WoR_HUD_HUD_attach_widget_band_meter_orig [\n'
    '\t:i $printf$%s("WoR_HUD: band meter placeholder ran, plugin swap missing")\n'
    '\t:i endfunction\n]\n')
