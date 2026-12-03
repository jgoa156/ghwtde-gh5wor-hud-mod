"""The GH5 / Warriors of Rock single-guitar HUD (descs for the DE's nxgui HUD), laid out like WoR's 1-player screen:

  * rock meter: WoR's rock tube (RM_Base + red/yellow/green LEDs) on the LEFT highway border, with a needle that
    slides up it. The DE drives the slide (BAND_side_meter -> side_meter_needle_pos, theme flag d38da2b2); the LEDs
    come from the band meter's light alphas, so they also work where the DE hides side meters (career);
  * star power: WoR's SP tube on the RIGHT border, filled by six segments driven by the DE's SP tube widget;
  * multiplier: GH3:WoR's x1..x4 badge at the top of the SP tube, with the note-streak lights on its arm
    (nixie_texture; the badge images are this theme's multiplier textures, theme keys f8885a0f / d99b7552);
  * score: WoR's score box with the star (star count inside), the star-progress fill behind its slot and the
    note-streak box underneath (bottom right of the highway).

All coordinates are on the 1280x720 HUD canvas: every descinterface instance is placed so its desc coordinates ARE
canvas coordinates. Elements the DE drives but WoR doesn't show are kept as hidden dummies so every prop resolves.
The tuning values below were set against GH5 footage and the user's in-game tests; the history is in docs/MODLOG.md.
"""
import copy
import math

import paths
from desc_gen import E, desc

SCORE_FONT = 'WoR_HUD_num_a1'  # WoR's fontgrid_numeral_a1, converted to the PC format (tools/wor_font.py), in the theme pak
FONT_SRC = {SCORE_FONT: paths.wor('ui_shared', 'fontgrid_numeral_a1.fnt.xen')}
# In-play messages (theme key d5927557): the DE's own bold gothic, always loaded from DATA\FONTS\wtde_fonts.pak.
# Never ship a second font in the theme pak: the game crashed unloading one (v0.19b).
MSG_FONT = '0x2e5a5f81'
BLANK = 'WoR_HUD_blank'      # fully transparent texture: hides sprites the DE drives (texture 0 draws a white quad)
G1 = (592.0, 350.0)          # player container position in the layout (the DE resolves alias_g1)
HUD_Z = 10.0                 # added to every element's draw priority: above the highway and its SP glow (z 6),
                             # below the fail vignette (25). z is compared screen-wide.

# ---------------------------------------------------------------- highway and tube geometry
# Highway edges on the canvas, computed like the DE (highway_2d generate_pos_table with highway_guitar1: playline
# 655, height 350, top width 160, widthoffsetfactor 2.2). Ultrawide stretches the HUD and the highway alike.
HW_PLAYLINE, HW_HEIGHT, HW_TOP_W, HW_WIDTH_FACTOR = 655.0, 350.0, 160.0, 2.2
HW_BOTTOM_W = HW_TOP_W + HW_TOP_W * HW_WIDTH_FACTOR
LEFT_EDGE = ((640.0 - HW_BOTTOM_W / 2, HW_PLAYLINE), (640.0 - HW_TOP_W / 2, HW_PLAYLINE - HW_HEIGHT))
RIGHT_EDGE = ((640.0 + HW_BOTTOM_W / 2, HW_PLAYLINE), (640.0 + HW_TOP_W / 2, HW_PLAYLINE - HW_HEIGHT))
# Tube textures (RM_Base / SP_Base, 64x256): the art carries a perspective lean and widens towards its curled end.
TEX_CENTER = (51.86, -0.040)      # tube centre line: x = a + b*y (texture px)
LED_BOTTOM, LED_TOP = 19.0, 242.0   # LED span along the tube, px from the texture bottom
# The rock needle's travel (health 0 -> 2, px from the texture bottom). The DE lights red below health 0.667, green
# above 1.333, and slides the needle linearly with health; WoR's LED art isn't in thirds (red 31-119, yellow 122-187,
# green 190-238 px). Over the LED span the needle sat in the red art when yellow lit and in the yellow art when green
# lit (user, 2026-10-11): the travel now puts health 0.667 / 1.333 on the art's red/yellow and yellow/green edges.
ZONE_RY, ZONE_YG = 120.5, 188.5
NEEDLE_H0 = ZONE_RY - (ZONE_YG - ZONE_RY)      # 52.5
NEEDLE_H2 = ZONE_YG + (ZONE_YG - ZONE_RY)      # 256.5 (the top cap at full health)
# 2026-10-11 test: the DE's 1-player needle path (script 0x3205f550) is piecewise with knots at 30% / 71% of its
# length for health 0.667 / 1.333, not thirds, so on our linear anchor the needle sat in the red art with yellow lit,
# reached the green art before green lit, failed mid-red and went past the top at full health. With the WoR theme
# our copy of that script (plugin swap) uses its own knots: health 0 / 0.667 / 1.333 / 2 -> these tube heights.
NEEDLE_STOPS = (31.0, ZONE_RY, ZONE_YG, 238.0)   # LED art: red from 31, green to 238 (texture px from the bottom)


DE_NEEDLE_KNOTS = ((0.0, 0.0), (11.0, -24.0), (28.0, -57.0), (41.0, -80.0))   # script 0x3205f550, 1 non-vocal player


def needle_knots():
    """The needle path points (the DE path's units: the anchor maps (0,0) -> NEEDLE_H0, DE_NEEDLE_END -> NEEDLE_H2)."""
    out = []
    for h in NEEDLE_STOPS:
        g = (h - NEEDLE_H0) / (NEEDLE_H2 - NEEDLE_H0)
        out.append((DE_NEEDLE_END[0] * g, DE_NEEDLE_END[1] * g))
    return out
# WoR's placement (guitar_tweaks highway_guitar1 + setup_sidebar_rockmeter + the sidebar meter descs): the sidebar
# container sits on the edge line 25% of the highway height below the playline, rotated by the edge angle; the
# meter desc goes in it at (-5,-130), scale 0.7 (star power mirrored). The tube sprite's bottom-centre sits at
# ROCK/SP_TUBE_BOTTOM in that container.
RAIL_SX = RAIL_SY = 0.7
SIDEBAR_Y = HW_PLAYLINE + 0.25 * HW_HEIGHT
SIDEBAR_X = (640.0 - HW_BOTTOM_W / 2) - 0.25 * (HW_BOTTOM_W - HW_TOP_W) / 2
ROCK_TUBE_BOTTOM = (-23.954, -130.0)
SP_TUBE_BOTTOM = (26.031, -130.772)
RAIL_TUCK_LEFT, RAIL_TUCK_RIGHT = 3.0, 5.0   # initial shift towards the highway (before on_border aligns them)
DE_NEEDLE_END = (41.0, -80.0)       # the DE's 1-player side meter needle path: health 0 -> (0,0), 2 -> this

# The tubes lie ON the WoR highway border, coaxial with it. Border centre lines measured in game (x = a + b*(710-y),
# game px); the side-meter descs draw at game = canvas + RAIL_GAME_CAL.
BORDER_LINE_L = (352.5, 0.518)
BORDER_LINE_R = (927.5, -0.517)
RAIL_GAME_CAL = (1.0, 9.0)
RAIL_ALIGN_D = 130.0            # tube height (texture px above the bottom) where the centre lines are made to meet
RAIL_TILT = 1.75                # extra lean of each tube's top towards the highway (deg)
RAIL_OUTSET = (-13.4, 15.7)     # horizontal canvas px from the border centre line (rock, star power)

# ---------------------------------------------------------------- look: tints, shadows, layering
RAIL_TINT_L = (217, 217, 217, 255)  # rock tube art
RAIL_TINT_R = (255, 255, 255, 255)  # star power tube art
STREAK_NUM_Z = 3.2013   # 2026-11-06: the note streak under the score (a unique z the plugin finds it by: shown from 10 on)
SCORE_TINT = (161, 161, 161, 255)   # score box art + glass
STREAK_TINT = (171, 171, 171, 255)  # streak box art + front
RAIL_SHADOW_A = 0.6                 # tube drop shadow (the tube art tinted black)
RAIL_SHADOW_OFF = (1.5, 2.0)        # canvas px, down-right
RAIL_GAP_FILL = (2.0, 4.0)          # black tube copies shifted towards the highway: no gap to the border
# Soft black ball behind each tube's curled end (WoR's circle_gradient_64 tinted black), under the highway surface.
VOID_D = 28.0                   # diameter, canvas px
VOID_STACK = 2                  # copies stacked for a harder edge (1-(1-a)^n)
VOID_A = 1.0
VOID_ROW = 236.0                # tube texture row of the ball centre
VOID_OFF = ((0.0, 0.0), (0.0, 0.0))   # extra canvas (x, y) per side (rock, star power)
# Outer shadows: rings of black copies of each target's own art at low alpha (a faked blur from the extracted texture).
OUTER_SHADOW = True
OUTER_SHADOW_RINGS = ((1.5, 0.036), (3.0, 0.024), (5.0, 0.016), (7.5, 0.01))   # (radius canvas px, alpha per copy)
OUTER_SHADOW_BIAS = (1.0, 1.5)
OUTER_SHADOW_TARGETS = {'score_back': None, 'streak_box': None, 'band_hud_star_overlay': None,
                        'rm_back': 3.005, 'sp_back': 3.005}   # id -> absolute z (None: just under the target)

# Absolute draw priorities by local_id, set after lift(): the tubes draw just above the highway border (sidebar
# sprites z 3) and below the strikeline cups (3.1-3.9) and gems; the multiplier badge (its arm goes behind the
# highway) and the tube balls draw under the highway surface (0.1).
RAIL_Z = {'rm_shadow': 3.01, 'sp_shadow': 3.01, 'rm_gap0': 3.012, 'rm_gap1': 3.012, 'sp_gap0': 3.012, 'sp_gap1': 3.012,
          'rm_back': 3.015, 'sp_back': 3.015, 'lights_bg': 3.02, 'red_light': 3.04, 'yellow_light': 3.04,
          'green_light': 3.04, 'sp_base': 3.02, 'sp_marker': 3.08,
          'needle_anchor': 3.09, 'side_meter_needle': 3.09, 'side_meter_red_ON': 3.06, 'nixie': 0.05,
          'nixie_stick': 0.049}   # under the ring; not 0.05: the plugin's badge test (is_our_badge)
RAIL_Z.update({f'sp_seg{i}': 3.05 for i in range(6)})
RAIL_Z['sp_clip'] = 3.05
RAIL_Z.update({f'sp_feather{k}': 3.05 for k in range(32)})
RAIL_Z.update({f'sp_feather_fill{k}': 3.05 for k in range(32)})
RAIL_Z.update({'sp_glow_bottom': 3.055, 'sp_cap_w': 3.06, 'sp_cap_c': 3.06, 'sp_burst0': 3.07, 'sp_burst1': 3.07,
               'sp_burst2': 3.07})
RAIL_Z.update({f'{t}_void{n}': 0.04 for t in ('rm', 'sp') for n in ('', '1', '2', '3')})


def edge_angle(edge):
    (x0, y0), (x1, y1) = edge
    return math.degrees(math.atan2(x1 - x0, y0 - y1))      # degrees clockwise from vertical


def rot(v, deg):
    """Rotate a canvas vector clockwise (y down) by deg, as the GUI does for rot_angle > 0."""
    a = math.radians(deg)
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))


def add(*vs):
    return (sum(v[0] for v in vs), sum(v[1] for v in vs))


def scale(v, k):
    return (v[0] * k, v[1] * k)


class Rail:
    """One sidebar tube. The sprite is anchored at its texture bottom-centre (just (0,1)), mirrored by a negative x
    scale; a texture pixel q maps to pos + R(rot) * ((qx - 32) * sx, (qy - 256) * RAIL_SY)."""

    def __init__(self, edge, outward, mirror):
        self.sx = -RAIL_SX if mirror else RAIL_SX
        self.edge, self.outward = edge, outward
        self.rot = edge_angle(edge)        # WoR: the meter is unrotated inside the edge-rotated sidebar container
        container = (640.0 + outward * (640.0 - SIDEBAR_X), SIDEBAR_Y)
        self.pos = add(container, rot(SP_TUBE_BOTTOM if mirror else ROCK_TUBE_BOTTOM, self.rot),
                       rot((-outward * (RAIL_TUCK_RIGHT if mirror else RAIL_TUCK_LEFT), 0.0), self.rot))
        self.refresh()

    def refresh(self):
        c0, c1 = self.at(LED_BOTTOM), self.at(LED_TOP)
        self.angle = math.degrees(math.atan2(c1[0] - c0[0], c0[1] - c1[1]))     # centre-line angle on screen

    def tex(self, q):
        """Canvas point of texture pixel q."""
        return add(self.pos, rot(((q[0] - 32.0) * self.sx, (q[1] - 256.0) * RAIL_SY), self.rot))

    def at(self, d):
        """Canvas point on the tube's centre line, d texture px above the texture bottom."""
        y = 256.0 - d
        return self.tex((TEX_CENTER[0] + TEX_CENTER[1] * y, y))

    def sprite(self, local_id, texture, z, blend='Blend', offset=(0.0, 0.0), **kw):
        return E(local_id, 'SpriteElement', pos=add(self.pos, offset), dims=(64, 256), just=(0, 1),
                 scale=(self.sx, RAIL_SY), rot=self.rot, z=z, texture=texture, blend=blend, **kw)


def on_border(rail, line):
    """Rotate the rail about its anchor so its centre line runs parallel to the border line (+RAIL_TILT), then shift
    it horizontally onto the line at RAIL_ALIGN_D, plus RAIL_OUTSET."""
    a, b = line
    target = math.degrees(math.atan2(b, 1.0)) + (RAIL_TILT if rail.outward < 0 else -RAIL_TILT)
    rail.rot += target - rail.angle
    rail.refresh()
    p = rail.at(RAIL_ALIGN_D)
    tx = a + b * (710.0 - (p[1] + RAIL_GAME_CAL[1])) - RAIL_GAME_CAL[0]
    rail.pos = (rail.pos[0] + tx - p[0] + (RAIL_OUTSET[0] if rail.outward < 0 else RAIL_OUTSET[1]), rail.pos[1])
    rail.refresh()
    return rail


def make_rails():
    """(rock, star power) rails for the current settings; call again after changing them (mocks do)."""
    return (on_border(Rail(LEFT_EDGE, outward=-1.0, mirror=False), BORDER_LINE_L),   # rock meter: unmirrored (WoR)
            on_border(Rail(RIGHT_EDGE, outward=1.0, mirror=True), BORDER_LINE_R))    # star power: mirrored


LEFT, RIGHT = make_rails()


def dummy(local_id, kind='SpriteElement', **kw):
    if kind == 'TextBlockElement':
        return E(local_id, kind, alpha=0.0, hidden=True, font=SCORE_FONT, dims=(10, 10), **kw)
    if kind == 'SpriteElement':
        return E(local_id, kind, dims=(4, 4), texture=BLANK, alpha=0.0, **kw)
    return E(local_id, kind, dims=(4, 4), **kw)


def graveyard(local_id, children):
    """A zero-size window: clips the DE-driven elements WoR doesn't show, whatever the DE sets on them."""
    return E(local_id, 'windowelement', pos=(-64, -64), dims=(0, 0), just=(-1, -1), children=children)


def lift(root):
    """Add HUD_Z to every element's draw priority (keeps their relative order)."""
    def walk(e):
        e.z = e.z + HUD_Z
        for c in e.children:
            walk(c)
    walk(root)
    return root


def rail_z(root):
    def walk(e):
        if e.local_id in RAIL_Z:
            e.z = RAIL_Z[e.local_id]
        for c in e.children:
            walk(c)
    walk(root)
    return root


def add_outer_shadows(root):
    if not OUTER_SHADOW:
        return root

    def walk(e):
        out = []
        for c in e.children:
            walk(c)
            if c.local_id in OUTER_SHADOW_TARGETS:
                n = 0
                for r, a in OUTER_SHADOW_RINGS:
                    nd = 8 if r < 8.0 else 12            # more copies on wide rings so the blur stays smooth
                    for k in range(nd):
                        ang = math.radians(360.0 / nd * k)
                        s = copy.deepcopy(c)
                        s.children = []
                        s.local_id = f'{c.local_id}_os{n}'
                        s.pos = (c.pos[0] + OUTER_SHADOW_BIAS[0] + r * math.cos(ang),
                                 c.pos[1] + OUTER_SHADOW_BIAS[1] + r * math.sin(ang))
                        s.rgba, s.alpha = (0, 0, 0, 255), a
                        s.extra = dict(c.extra, blend='Blend')
                        zabs = OUTER_SHADOW_TARGETS[c.local_id]
                        if zabs is None:
                            s.z = c.z - 0.05
                        else:
                            RAIL_Z[s.local_id] = zabs
                        out.append(s)
                        n += 1
            out.append(c)
        e.children = out
    walk(root)
    return root


def tube_void_centres():
    return [(t, add(rail.tex((TEX_CENTER[0] + TEX_CENTER[1] * VOID_ROW, VOID_ROW)), off))
            for t, rail, off in (('rm', LEFT, VOID_OFF[0]), ('sp', RIGHT, VOID_OFF[1]))]


# ---------------------------------------------------------------- score / band meter (alias_band_meter)
SCORE_C = (1055.6, 581.0)       # centre of the 512x128 score box texture
SCORE_K = 0.775                 # WoR's own on-screen scale for it (1.35 * 0.7 * 0.82)
SCORE_X_K = 1.039               # GH5's box is ~8 px longer: box, star holder, star, bar and slot stretch about SCORE_C
# Everything else in the panel uses WoR's uidesc_star_meter offsets in its score_container frame (canvas units per
# frame unit K0; score_bg centre at BG_OFF in that frame).
K0 = SCORE_K / 1.35
BG_OFF = (37.011, 16.931)
# GH5 digits are wider (pitch 19 vs 18) ... (x1.15 more, user 2026-10-25: wider, as WoR); x0.86 (user 2026-10-26, mock
# docs/mocks/mock_vocals_v4.jpg: "way too stretched", 0.86 as wide, height kept)
SCORE_TEXT_KX = 1.242 * 0.92    # 2.16 (polish 4.17, mock_polish_v1 sheet 3: WoR's pitch 19, ours 17.7): x0.86 -> x0.92
SCORE_TEXT_KY = 1.147           # ... and taller than WoR's numerals (x0.91, 2026-10-25: WoR's 10.5 x 17 proportions)
SCORE_TEXT_K = 0.90             # overall score digit size, kept centred on the same line
# 2.16 (polish 4.17 / 4.18, approved as mocked): the score digits SCORE_DY higher and SCORE_GAIN as bright (WoR 240,
# ours 223); the streak digits STREAK_DY higher, pitch x STREAK_KX (WoR 18.5, ours 17.5), WoR's orange (211,99,38
# through the glass: ours rgba 255,128,0 showed 234,118,1). The digits sit under glasses (score_front, streak_front)
# that shade them by row: over the digit windows (texel rows / columns y0, y1, x0, x1) the glass lets the moved digits
# through as it did before the move (_glass_shift), so they keep the look the mock gave them
SCORE_DY, SCORE_GAIN, SCORE_GLASS_WIN = -2.0, 240.0 / 223.0, (42, 65, 64, 336)
STREAK_DY, STREAK_KX, STREAK_GLASS_WIN = -3.7, 18.5 / 17.5, (11, 39, 64, 232)
STREAK_NUM_RGBA = (230, 107, 41, 255)
SCORE_TEXT_SHIFT = (0.4, -2.0 + SCORE_DY)
STAR_K = 1.14                   # gold star size
STAR_SHIFT = (4.2, -1.0)        # relative to the (stretched) panel
STAR_ART_C = (63.69, 70.73)     # centre of mass of the filled gold star in its 128 px texture
STAR_OVERLAY_PX = 3.0           # gold outline (overlay/shine/glow) grows by this many px
STAR_BAR_RGBA = (255, 221, 137, 255)   # compare_wor 2026-10-28: (215,182,105) showed (170,150,81); WoR (202,175,108)
# # calibration 2026-10-28: WoR's star bar (201,175,112) on screen
STAR_NUM_RGBA = (235, 192, 50, 255)   # calibration 2026-10-28: WoR's saturated gold numeral (was 249,193,34: pale cream on screen)
STAR_BG_RGBA = (130, 126, 128, 255)   # dims the silver frame's grey centre to GH5's
STAR_NUM_K = 0.77               # star count size
STAR_NUM_NUDGE = (-0.8, -2.0 + 2 / 1.5)   # centred on the gold star's shape, 2 px (1080p) lower like GH5
STREAK_SHIFT = (-1.6, 1.0)      # relative to the panel (not stretched)
STREAK_TEXT_Y = 1.55            # streak-texture px from its centre
STREAK_RIGHT = 98.0             # streak text right edge, streak-texture px from its centre
STREAK_NUM_K = 0.555            # streak digit size


def sx(p):
    """Stretch a canvas point horizontally about the score box centre (SCORE_X_K)."""
    return (SCORE_C[0] + (p[0] - SCORE_C[0]) * SCORE_X_K, p[1])


def sm(x, y):
    """Canvas point of a WoR star_meter score_container-frame point."""
    return (SCORE_C[0] + (x - BG_OFF[0]) * K0, SCORE_C[1] + (y - BG_OFF[1]) * K0)


# ---------------------------------------------------------------- star power fill
SP_SEGMENTS = 6
# The DE's SP tube widget sets the stock fill names hud_rock_tube_glow_full / _b on the segments (and the stock
# textures shadow ours from the 2nd song on). The segments start on our own names; the HUD fixes plugin swaps the
# stock names for these on WoR segments. Without the plugin the DE sets the stock names, as before.
SP_FILL_MARKER = 'WoR_HUD_spseg'
SP_FILL_NAMES = (('hud_rock_tube_glow_full', 'WoR_HUD_spseg'), ('hud_rock_tube_glow_full_b', 'WoR_HUD_spseg_b'))
SP_DEFAULT_SCALE = 0.3          # the DE's star-power tube scale for non-classic themes (hud_widgets)
SP_FILL_BAND = (0, 44, 64, 60)  # SP_Fill01 rows without its tapered top / bent tail (shipped as 64x16)
SP_FILL_FLIP = True             # mirrored like the tube (the DE overwrites the segments' scale, so it's baked in)
SP_FILL_COLS = (0, 28)          # fill band texture columns holding the fill art (after the flip)
SP_FILL_ROWS = (14.0, 237.0)    # SP_Base rows the six segments span
SP_FILL_RGBA = (20, 235, 180, 235)   # GH5's teal: baked into the fill textures (the sprites draw white), so the
                                     # charged fill's lightning stays white
SP_SPRITE_RGBA = (255, 255, 255, SP_FILL_RGBA[3])
# Smooth fill (HUD fixes plugin): the six segments sit in a clip window; the plugin hides segments 1-5, turns
# segment 0 into one glass-shaped fill along the whole tube (WoR_HUD_spfull / _b, drawn with the tube's own
# transform) and moves the window's top edge to the charge level. Without the plugin the window is static and the
# segments work as before.
SP_FULL_NAMES = ('WoR_HUD_spfull', 'WoR_HUD_spfull_b')
SP_CHARGED_BOLTS = ((3, -3.0), (9, 3.0))   # (crackle frame, texture px off the centre line) for the charged fill
SP_CHARGED_BOLT_K = 0.8
SP_CLIP_MARGIN = 6.0                 # canvas px around the fill inside the clip window
SP_RIM = 1.0                    # tube rim on each side, texture px (the fill sits inside the glass)
SP_SLANT_DEG = 8.3              # screen angle of a partial segment's top edge (level-ish, like the divider)
SP_MARKER_Y = 528.0             # GH5's half divider (canvas y); x = tube centre
SP_MARKER_ROT = 37.0            # SB_TubeNeedle01 turned into GH5's level-ish arch
SP_MARKER_K = 1.25              # GH5's divider spans the whole tube
# 2026-12-02 (user: "the needle in the star power tube shouldnt be as visible when star power is loaded";
# docs/mocks/mock_sp_needle_v1.png, "Build all four"): WoR's uidesc_hud_sidebar_starpowermeter draws its marker
# (SB_TubeNeedle01) at rgba (128,128,128,125), z 0.4 over the fills (0.2): in front of the charge, grey, half opacity
SP_MARKER_RGBA, SP_MARKER_A = (128, 128, 128, 255), 125 / 255.0

# GH5 star power lifecycle (docs/GH5_STAR_POWER_REFERENCE.md), driven by the HUD fixes plugin every frame:
# charging (< 50%): flat darker teal + WoR's soft tube glow at the bottom end (WoR Fill_Fudge_hider);
# ready (>= 50% or active): WoR's Mat_Sp_Ready_Fire look (SP_Fill_Glow02 under moving noise) as a seamless 60 fps
# loop, plus the white-hot cap at the fill top (WoR needle_white 1.0 + needle_color 0.5, SB_Tubeglow01);
# crossing 50%: a ball-lightning burst at the fill top (Ball_lightning01, 16 frames at 20 fps, WoR material rate).
SP_CHARGING_RGBA = (3, 228, 208, 235)   # compare_wor 2026-10-28: texture (8,58,44) showed (57,104,92); WoR (50,126,120)
#      # GH5 charging fill ~(30,117,105) on the dark tube
SP_PLASMA_FPS = 60                             # back to 60 (2026-10-22): the frames moved to the UI pak, no budget cap
SP_PLASMA_FRAMES = 120                        # 2 s loop
SP_PLASMA_NAMES = [f'WoR_HUD_spplasma_{i:03d}' for i in range(SP_PLASMA_FRAMES)]
# Texture resolution (user 2026-10-23: the star power tube must look sharper, its textures no longer bound by the theme
# pak budget): the tube's textures are shipped resampled (Lanczos, premultiplied) to SP_TEX_SS x their 64x256 art,
# the plasma frames (UI pak, 120 of them) to SP_PLASMA_SS x; the sprites keep their dims, so only the sampling changes
# (DXT5 4x4 blocks at 64 px wide were the visible blockiness at 4K)
# 2026-10-23, user test of 1.48: back to 1 (the art size). The textures carry ONE mip level (tools/png2img.js), so the
# 256 px fill drawn ~135 px wide at 4K aliased into blocks, and the fill no longer stayed inside the tube; every tube
# looked butchered. Sharper tubes need a mipmapped DDS first.
SP_TEX_SS, SP_PLASMA_SS = 1, 1
SP_SS_NAMES = ('WoR_HUD_sp_base', 'WoR_HUD_spfull', 'WoR_HUD_spfull_b', 'WoR_HUD_spneon_bottom', 'WoR_HUD_spneon_w',
               'WoR_HUD_spneon_c')
SP_ARC = dict(tile=27, overlap=6, glow_rgb=(110, 255, 235))   # 2.05 (user 2026-11-10: "twice its junctions"; was 55)
#   # 2026-11-06 (user: the charged lightning needs more
# junctions, like WoR's, and its colours): WoR's bolt tiled near its 4:1 aspect, a white core in a cyan glow
SP_PLASMA_COLOURS = dict(base=(2, 113, 94), hot=(4, 129, 94), dark=(1, 84, 84))   # x1.09: charged fill (88,165,157) vs WoR (96,180,171)   # calibration 2026-10-28: WoR's teal (was light blue)
#   # lighter blue, less white wash:
SP_PLASMA_CORE_K = 0.15                      # the white lightning stands out (user 2026-10-09, mock B verify/mock_sp_tube_v3.png)
SP_FLAT_BOTTOM = False                       # the fill runs down to the glass end's arch (glass_mask), not flat
SP_NEON_HALO = (2.8, 2.3)   # 2026-10-28: top glow (118..138,196..201,183..189) vs WoR (163,255,245)
#                    # neon halo blur / gain (user 2026-10-22: WoR's bottom neon blurrier, more glow;
                                             # was the defaults 1.4 / 1.8)
SP_FILL_ARC_RGB = (70, 160, 230)              # the fill-coloured arc under the cap (wor_art.fill_arc)
SP_NEON_CORE_BLUR = (1.2, 2.3)               # 1.70: WoR's charged top / bottom glows are soft blobs: core blur, gain
SP_TOP_EDGE = True                            # 2026-10-28: sp_glow_bottom (never visible) becomes the charging fill's soft top edge
SP_EDGE_PROFILE = [[-9.5, 67, 114, 110], [-9.0, 76, 146, 140], [-8.5, 88, 157, 148], [-8.0, 97, 188, 177], [-7.5, 96, 190, 180], [-7.0, 95, 192, 182], [-6.5, 81, 178, 167], [-6.0, 66, 154, 147], [-5.5, 58, 142, 136], [-5.0, 52, 132, 127], [-4.5, 48, 124, 118], [-4.0, 48, 119, 114], [-3.5, 46, 118, 111], [-3.0, 44, 116, 108], [-2.5, 42, 110, 106], [-2.0, 41, 107, 103], [-1.5, 41, 105, 100], [-1.0, 38, 104, 96], [-0.5, 37, 103, 95], [0.0, 36, 103, 94], [0.5, 36, 101, 95], [1.0, 35, 101, 94], [1.5, 38, 103, 99], [2.0, 42, 107, 104], [2.5, 42, 110, 103], [3.0, 45, 115, 108], [3.5, 47, 119, 111], [4.0, 50, 120, 113], [4.5, 50, 123, 117], [5.0, 51, 125, 118], [5.5, 53, 125, 120], [6.0, 51, 124, 119], [6.5, 52, 125, 121], [7.0, 54, 128, 123], [7.5, 57, 128, 124], [8.0, 94, 167, 163], [8.5, 70, 139, 136], [9.0, 84, 151, 148], [9.5, 128, 175, 175]]   # (canvas units across the tube from its axis, r, g, b): the charging fill's on-screen colour, 1.81 run (user 2026-10-28: the edge's flat colour read as another arc)
SP_EDGE_RGB = (53, 128, 120)                  # the charging fill's on-screen colour (compare_wor, 1.79 run)
SP_EDGE_GEOM = dict(width=21.0,   # 2026-11-06: the glass interior is 22.0 wide (sp_wall_width)
 wall_soft=0.8, fade_in=2.5, solid=2.8, fade_out=2.5, slope_deg=2.0, dome=1.8)   # dome: the ends sit this much lower (user 2026-10-28: 'too straight'; WoR's top is rounded)   # canvas units
SP_CAP_ROT = 6.5                              # 2026-10-28: the top glow lies along WoR's fill-top slope (was the needle's 37)
SP_CAP_CORE_SIZE = (12, 3)   # user 2026-10-28: top arc ~2 px thinner (was 4 / 8)
#                   # top glow ellipses (texels; the sprite's x scale is k * SP_NEON_X_K)
SP_CAP_HALO_SIZE = (20, 8)                   # 2.05 (user 2026-11-10: the top + bottom glows "glowier"; mock_minor_v1 C): was (15, 6)
SP_CAP_HALO_GAIN = 1.7                       # the halo's falloff x this before clipping: a broader bright core
SP_NEON_TOP_CORE = (215, 255, 245)           # compare_wor 2026-10-28: top glow (172,255,255) vs WoR (163,255,245)
SP_BOTTOM_ARC_SHIFT = (1.0 + 2 / 1.5, 2.0 + 4 / 1.5)   # user 2026-10-28: 2 px right, 4 px down more (1080p px; canvas units)
SP_BOTTOM_TRACE = dict(core_px=1.7, halo_blur=2.2, halo_gain=4.4, inset=0.6)   # 2.05: halo 1.7x, wider (was 1.7 / 2.6)
#   # user 2026-10-28: 1.0 / 1.3 'too thin'   # user 2026-10-28: thinner, a perfect arc on the tube's bottom: traced along the fill's own bottom contour
SP_BAKE_BOTTOM_ARC = True                   # 2026-10-28: the sprite alone (the baked copy sat ~8 px over the cap)
SP_NEON_BOTTOM_TINT = (70, 255, 235)        # 2026-10-28: the bottom arc = WoR's SB_Tubeglow01 in this colour (WoR's bottom ~(100..144,255,245))
SP_NEON_BOTTOM_GAIN = 0.7   # 2026-10-28: ours (170..201,255,255) vs WoR (100..144,255,245)
SP_NEON_BOTTOM_RGB = (25, 255, 225)          # user 2026-10-28: the bottom glow's own colour and spread (WoR: broad saturated cyan band)
SP_NEON_BOTTOM_HALO = (2.2, 1.6)   # 2026-10-28: (3.5) 'TOO blurry'
SP_NEON_BOTTOM_CORE_BLUR = (0.9, 1.6)
SP_NEON_BOTTOM_CORE = (70, 255, 235)        # bottom glow (192..202,255,255) vs WoR (100..144,255,245): cyan core, not white
SP_NEON_RGB = (40, 230, 210)                 # neon needle halo: bottom edge of the ready fill (baked) + the fill-top cap
SP_NEON_NEEDLE = 'SB_TubeNeedle01'           # WoR's tube needle (the half divider's arc)
SP_BALL_NAMES = [f'WoR_HUD_spball_{i:02d}' for i in range(16)]
SP_BALL_FPS = 20
SP_BURST = (((0.0, 0.0), 0.0), ((-6.0, -8.0), 0.0), ((5.0, -12.0), 0.0))   # (canvas offset from the fill top, scale): scale 0 = burst off (user 2026-10-09: pixelated; was 0.9 / 0.6 / 0.5)
SP_BURST_RGBA = (200, 255, 255, 255)
SP_BURST_TIME = (0.4, 0.8)                    # full until 0.4 s, faded out by 0.8 s
SP_GLOW_NAMES = ('WoR_HUD_spneon_bottom', 'WoR_HUD_spneon_w', 'WoR_HUD_spneon_c')   # neon needles: bottom (core+halo), cap core, cap halo
SP_GLOW_BOTTOM_LEVEL = 0.011                 # bottom needle masks the fill's bottom end (user 2026-10-09: 0.035 sat ~5 px too high)
SP_NEON_X_K = 1.35   # compare 2026-10-28: WoR's top glow spans the fill (was 1.0)
#                           # the neon needles exactly like the half divider (user 2026-10-27: 'angled EXACTLY
                                             # like the middle needle'; 0.75 since 2026-10-09)
SP_NEON_BOTTOM_SHIFT = (1.0, 2.0)            # user 2026-10-27: bottom ring 1px right, 1-2px down (canvas units)
SP_NEON_BOTTOM_DOWN = 4.0                    # user 2026-10-27/28: 2 + 2 more down the tube, along its axis
SP_NEON_BOTTOM_ROT = 0.0                    # the bottom needle at the divider's angle too (2026-10-27; -5 since 2026-10-09)
# the bottom needle glows a bit less than the top one (WoR; user 2026-10-09): alpha 0.7 vs the cap's 1.0
SP_GLOW_SPRITES = (('sp_glow_bottom', None, None, (255, 255, 255, 255), 0.0),   # bottom neon now baked in the fill;    # (id, scale, rot vs tube, rgba,
                   ('sp_cap_w', None, None, (255, 255, 255, 255), 1.0),           #  alpha when shown); the cap
                   ('sp_cap_c', None, None, (255, 255, 255, 255), 1.0))           #  needle uses the divider's rot/scale
SP_FEATHER_H = 12.0                          # soft fill top: canvas units above the level faded in bands
# band alphas, nearest the level first: 16 thin bands on the same curve as the 8 before (user 2026-10-27: the charged
# fill's white top showed its 8 steps along the slanted glass, 'pixelated')
SP_FEATHER_ALPHA = tuple(round(0.80 * (1.0 - k / 16.0) ** 1.25 + 0.01, 3) for k in range(16))
# the windows are nested (window k spans from the level up through band k, so band j is covered by windows j..n-1 and
# no two windows share an inner edge: no seam lines); with Add blending each window carries the alpha increment
SP_FEATHER_INC = tuple(a - b for a, b in zip(SP_FEATHER_ALPHA, SP_FEATHER_ALPHA[1:] + (0.0,)))
# 2026-10-28 (plugin 1.68, user: the fill's top still a straight cut under a floating arc, charged and charging): the
# feather windows are now the fill's domed top: non-overlapping slices, each as opaque as the fill itself
SP_DOME_ALPHA = round(SP_FILL_RGBA[3] / 255.0 / 16, 4)   # 1.77: each of the 16 nested bands adds 1/16 of the fill
SP_SNAP = 0.04                               # level jumps bigger than this snap (GH5: phrase gains jump); smaller
                                             # changes (whammy, drain: the DE updates ~10 times a second) glide
SP_LEVEL_STEPS = 64                           # plugin table: fill-top point on the tube centre line per level step


def sp_tube_width(y):
    """Width of SP_Base's tube at texture row y (alpha span: 22 px at row 20, 30 px at row 220)."""
    return 22.0 + 0.04 * (y - 20.0)


# The glass's bottom end in SP_Base (texture px, before the mirror): a concave arch, its lighter rim low at the left
# (where the hook-shaped tail hangs below), up to ~223 between columns 48 and 52, down again at the right edge (read
# off the enlarged art, 2026-10-27: the fill used to end flat above it and the neon sat too high, user crops)
SP_GLASS_END = ((28.0, 240.0), (31.0, 236.5), (34.0, 233.5), (39.0, 229.0),   # user 2026-10-28: the arc's screen-right
                (44.0, 224.8), (48.0, 223.2), (52.0, 223.0),                   # end bends down: texture left (the tube
                (55.0, 224.6), (58.0, 228.5))                                  # is mirrored; its tilt eats ~5 texels)
SP_GLASS_X = (29, 57)            # glass interior columns (between the rims)


def glass_end_row(x):
    """Texture row of the glass end's rim at column x (piecewise linear through SP_GLASS_END)."""
    pts = SP_GLASS_END
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


def glass_mask(tube_png):
    """SP_Base's glass interior (64x256 alpha, 0..255): between the rims (SP_GLASS_X), from the fill's top row down to
    just above the glass end's arch (SP_GLASS_END), inside the tube's own alpha; softened like the fill."""
    import numpy as np
    from PIL import Image, ImageFilter
    tube = np.asarray(Image.open(tube_png).convert('RGBA')).astype(float)
    h, w = tube.shape[:2]
    S = 4                                           # the arch drawn at 4x for a smooth edge
    big = np.zeros((h * S, w * S))
    for X in range(SP_GLASS_X[0] * S, (SP_GLASS_X[1] + 1) * S):
        end = (glass_end_row(X / S) - 0.5) * S
        big[int((SP_FILL_ROWS[0] - 2) * S):int(end), X] = 255
    m = Image.fromarray(big.astype('uint8'), 'L').resize((w, h), Image.LANCZOS)
    m = np.minimum(np.asarray(m).astype(float), np.where(tube[..., 3] > 128, 255.0, 0.0))
    return Image.fromarray(m.astype('uint8'), 'L').filter(ImageFilter.GaussianBlur(0.6))


def clip_to(im, mask):
    """im (RGBA) with its alpha limited to mask (L, same size)."""
    from PIL import ImageChops
    im = im.copy()
    im.putalpha(ImageChops.darker(im.getchannel('A'), mask))
    return im


def sp_divider_row():
    """SP_Base texture row (from the top) of the half divider: where the tube centre line crosses SP_MARKER_Y."""
    lo, hi = 0.0, 256.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if RIGHT.at(256.0 - mid)[1] < SP_MARKER_Y:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def sp_fill_rows():
    """[(top row, bottom row)] of the segments, bottom first: the lower half runs from the tube end to the half
    divider, the upper half from the divider to the top, so 50% (3 full segments) ends at the needle."""
    d, n = sp_divider_row(), SP_SEGMENTS // 2
    lo, hi = (SP_FILL_ROWS[1] - d) / n, (d - SP_FILL_ROWS[0]) / n
    return ([(SP_FILL_ROWS[1] - (i + 1) * lo, SP_FILL_ROWS[1] - i * lo) for i in range(n)]
            + [(d - (i + 1) * hi, d - i * hi) for i in range(n)])


def sp_slant_geom():
    """(D, slope) of the slanted fill cut: slope = local dy/dx (canvas), D = half the vertical spread of the cut over
    the fill's width (canvas px)."""
    slope = math.tan(math.radians(SP_SLANT_DEG - RIGHT.rot))
    width = (sp_tube_width(125.0) - 2 * SP_RIM) * RAIL_SX
    return abs(slope) * width / 2, slope


def seg_canvas_size():
    """(height, width) of the mean segment on the canvas: the shared slanted fill texture is made for it."""
    h = (SP_FILL_ROWS[1] - SP_FILL_ROWS[0]) / SP_SEGMENTS * RAIL_SY
    w = (sp_tube_width(125.0) - 2 * SP_RIM) * RAIL_SX * 64.0 / (SP_FILL_COLS[1] - SP_FILL_COLS[0] + 1)
    return h, w


def sp_clip_rect():
    """(x, y, w, h) on the canvas of the clip window around the whole fill (static size = no clipping)."""
    pts = []
    for row in (SP_FILL_ROWS[0], SP_FILL_ROWS[1]):
        half = sp_tube_width(row) / 2
        c = TEX_CENTER[0] + TEX_CENTER[1] * row
        pts += [RIGHT.tex((c - half, row)), RIGHT.tex((c + half, row))]
    x0, x1 = min(p[0] for p in pts) - SP_CLIP_MARGIN, max(p[0] for p in pts) + SP_CLIP_MARGIN
    y0, y1 = min(p[1] for p in pts) - SP_CLIP_MARGIN, max(p[1] for p in pts) + SP_CLIP_MARGIN
    return (x0, y0, x1 - x0, y1 - y0)


def sp_level_points():
    """Canvas y of the fill's bottom, the half divider and the top on the tube centre line (0%, 50%, 100%)."""
    return (RIGHT.at(256.0 - SP_FILL_ROWS[1])[1], SP_MARKER_Y, RIGHT.at(256.0 - SP_FILL_ROWS[0])[1])


def sp_level_y(level):
    """Canvas y of the fill top at a level (0..1), piecewise through the half divider (as the plugin's level_y)."""
    l0, l50, l100 = sp_level_points()
    return l0 + (l50 - l0) * level / 0.5 if level <= 0.5 else l50 + (l100 - l50) * (level - 0.5) / 0.5


def sp_level_point(level):
    """Point on the star power tube's centre line at the fill top for a level (0..1)."""
    y = sp_level_y(level)
    lo, hi = 0.0, 256.0
    for _ in range(50):
        mid = (lo + hi) / 2
        if RIGHT.at(mid)[1] > y:
            lo = mid
        else:
            hi = mid
    return RIGHT.at((lo + hi) / 2)


def sp_effect_sprites():
    """Bottom glow, fill-top cap and burst sprites (hidden; the plugin places and shows them)."""
    out = []
    for (lid, k, rot_off, rgba, _), tex in zip(SP_GLOW_SPRITES, SP_GLOW_NAMES):
        pos = sp_level_point(0.5)
        if lid == 'sp_glow_bottom':   # + SP_NEON_BOTTOM_DOWN along the tube axis, towards its bottom end
            p0, p1 = sp_level_point(SP_GLOW_BOTTOM_LEVEL), sp_level_point(SP_GLOW_BOTTOM_LEVEL + 0.1)
            ax, ay = p0[0] - p1[0], p0[1] - p1[1]
            n = math.hypot(ax, ay)
            pos = add(p0, SP_NEON_BOTTOM_SHIFT, (ax / n * SP_NEON_BOTTOM_DOWN, ay / n * SP_NEON_BOTTOM_DOWN))
        if k is None:   # neon needle cap: drawn like the half divider (same texture frame, rotation and scale)
            k, rot = RAIL_SX * 1.1 * SP_MARKER_K, SP_MARKER_ROT + SP_NEON_BOTTOM_ROT if lid == 'sp_glow_bottom' else SP_CAP_ROT
            sc = (k * SP_NEON_X_K, k)
        else:
            rot, sc = RIGHT.angle + rot_off, (k, k)
        edge = lid == 'sp_glow_bottom' and SP_TOP_EDGE   # 2026-10-28: this sprite is the charging fill's soft top edge
        out.append(E(lid, 'SpriteElement', pos=pos, dims=(64, 64), scale=sc, rot=0.0 if edge else rot, z=3.6 if edge else 3.06,
                     alpha=0.0, rgba=rgba, texture=tex, blend='Blend' if edge else 'Add'))
    for i, (off, k) in enumerate(SP_BURST):
        out.append(E(f'sp_burst{i}', 'SpriteElement', pos=add(sp_level_point(0.5), off), dims=(32, 32), scale=(k, k),
                     z=3.07, alpha=0.0, rgba=SP_BURST_RGBA, texture=SP_BALL_NAMES[0], blend='Add'))
    return out


def plugin_geometry():
    """Values the HUD fixes plugin needs (written into plugin/src/names.h by tools/gen_plugin_names.py)."""
    x, y, w, h = sp_clip_rect()
    return {'kClipX': x, 'kClipY': y, 'kClipW': w, 'kClipH': h,
            'kFillX': RIGHT.pos[0], 'kFillY': RIGHT.pos[1], 'kFillSX': RIGHT.sx, 'kFillSY': RAIL_SY,
            'kLevel0': sp_level_points()[0], 'kLevel50': sp_level_points()[1], 'kLevel100': sp_level_points()[2],
            **dict(zip(('kEdgeX0', 'kEdgeY0', 'kEdgeSlope'), sp_wall_line()))}


def sp_wall_line():
    """(x0, y0, dx/dy) of the glass interior's centre line on screen (the texture column between SP_GLASS_X through
    RIGHT): the fill's walls run parallel to it. 2026-11-06 (user: the top edge and the fill looked like 'two rectangles
    together, unaligned'): the edge sprite rode the level path, which slants 0.556 against the walls' 0.505."""
    c = (SP_GLASS_X[0] + SP_GLASS_X[1]) / 2
    p0, p1 = RIGHT.tex((c, 60.0)), RIGHT.tex((c, 220.0))
    return p0[0], p0[1], (p1[0] - p0[0]) / (p1[1] - p0[1])


def sp_edge_scale():
    """(sx, sy) the edge sprite (sp_glow_bottom) is drawn at, as sp_effect_sprites gives it."""
    k = RAIL_SX * 1.1 * SP_MARKER_K
    return k * SP_NEON_X_K, k


def sp_edge_table(fill_png, n=SP_LEVEL_STEPS, below=2.0):
    """[(centre x at the level's height, x scale factor)] for levels i / n: the charging top edge sprite fitted to the
    fill's real span (alpha > 0.5 of the shipped spfull, horizontally on screen, `below` units under the level, inside
    the edge's opaque band). 2026-11-08 (user: a tab stuck out of the glass's top right just under the divider): the
    glass tapers (the fill is ~21.8 units wide at the bottom, ~17 at the divider, ~12.5 at the top) while the edge
    sprite stayed SP_EDGE_GEOM['width'] wide on the walls' centre line, so it hung ~5 units out at 45-50%."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(fill_png).convert('RGBA'))[:, :, 3] / 255.0
    o = np.array(RIGHT.tex((0.0, 0.0)))
    m = np.linalg.inv(np.array([np.array(RIGHT.tex((1.0, 0.0))) - o, np.array(RIGHT.tex((0.0, 1.0))) - o]).T)
    axis = sp_wall_line()[2]
    xs = np.arange(760.0, 960.0, 0.05)
    out = []
    for i in range(n + 1):
        lv = min(max(i / n, 0.01), 0.99)
        y = sp_level_y(lv) + below
        c, r = m @ (np.stack([xs, np.full_like(xs, y)]) - o[:, None]) - 0.5   # texel centres (bilinear, as drawn)
        c0, r0 = np.floor(c).astype(int), np.floor(r).astype(int)
        fc, fr = c - c0, r - r0
        ok = (c0 >= 0) & (c0 + 1 < a.shape[1]) & (r0 >= 0) & (r0 + 1 < a.shape[0])
        v = np.zeros_like(xs)
        c0, r0, fc, fr = c0[ok], r0[ok], fc[ok], fr[ok]
        v[ok] = ((a[r0, c0] * (1 - fc) + a[r0, c0 + 1] * fc) * (1 - fr)
                 + (a[r0 + 1, c0] * (1 - fc) + a[r0 + 1, c0 + 1] * fc) * fr)
        x = xs[v > 0.5]
        out.append(((x[0] + x[-1]) / 2 - below * axis, (x[-1] - x[0]) / SP_EDGE_GEOM['width']) if len(x) else None)
    # the lowest levels' line runs through the glass end's arch (a short or no span): those take the first level whose
    # span is the full glass (within a texel of the widest)
    widest = max(v[1] for v in out if v)
    first = next(i for i, v in enumerate(out) if v and v[1] * SP_EDGE_GEOM['width'] > widest * SP_EDGE_GEOM['width'] - 0.8)
    y_first = sp_level_y(first / n)
    return [(out[first][0] + (sp_level_y(i / n) - y_first) * axis, out[first][1]) for i in range(first)] + out[first:]


def sp_wall_width():
    """Horizontal width of the glass interior on screen (canvas units)."""
    s = sp_wall_line()[2]
    l, r = RIGHT.tex((SP_GLASS_X[0], 150.0)), RIGHT.tex((SP_GLASS_X[1], 150.0))
    return abs((r[0] - l[0]) - (r[1] - l[1]) * s)


def sp_segments():
    """Six sprite segments in a clip window; the DE writes each one's texture and scale (glow{i}_texture /
    glow{i}_scale). The shared fill texture is a parallelogram, so each sprite is taller by the slant and sits d lower
    (the content bottom at the tube centre stays put); the slant margin scales with the segment's height. Children
    of the window are placed relative to its top-left corner."""
    seg_h = seg_canvas_size()[0]
    cx, cy, cw, ch = sp_clip_rect()
    segs = []
    for i, (top, y0) in enumerate(sp_fill_rows()):
        ym = y0 - (y0 - top) / 2
        wc = (sp_tube_width(ym) - 2 * SP_RIM) * RAIL_SX * 64.0 / (SP_FILL_COLS[1] - SP_FILL_COLS[0] + 1)
        content_c = ((SP_FILL_COLS[0] + SP_FILL_COLS[1] + 1) / 2 / 64.0 - 0.5) * wc
        base = add(RIGHT.tex((TEX_CENTER[0] + TEX_CENTER[1] * ym, y0)), rot((-content_c, 0.0), RIGHT.rot))
        h = (y0 - top) * RAIL_SY
        d = sp_slant_geom()[0] * h / seg_h
        base = add(base, rot((0.0, d), RIGHT.rot))
        h = h + 2 * d
        segs.append(E(f'sp_seg{i}', 'SpriteElement', pos=(base[0] - cx, base[1] - cy), just=(0, 1), rot=RIGHT.rot,
                      z=3.5, dims=(wc / SP_DEFAULT_SCALE, h / SP_DEFAULT_SCALE), scale=(SP_DEFAULT_SCALE, 0.0),
                      rgba=SP_SPRITE_RGBA, texture=SP_FILL_MARKER, blend='Add'))
    feathers = [E(f'sp_feather{k}', 'windowelement', pos=(cx, cy), dims=(cw, 0), just=(-1, -1), z=3.5, children=[
        E(f'sp_feather_fill{k}', 'SpriteElement', pos=(RIGHT.pos[0] - cx, RIGHT.pos[1] - cy), dims=(64, 256), just=(0, 1),
          scale=(RIGHT.sx, RAIL_SY), rot=RIGHT.rot, z=3.5, alpha=SP_DOME_ALPHA, texture=SP_FULL_NAMES[0], blend='Add')])
        for k in range(len(SP_FEATHER_ALPHA))]
    return [E('sp_clip', 'windowelement', pos=(cx, cy), dims=(cw, ch), just=(-1, -1), z=3.5, children=segs)] + feathers


def sp_marker_pos():
    """Point on the star power tube's centre line at canvas height SP_MARKER_Y."""
    lo, hi = LED_BOTTOM, LED_TOP
    for _ in range(40):
        mid = (lo + hi) / 2
        if RIGHT.at(mid)[1] > SP_MARKER_Y:
            lo = mid
        else:
            hi = mid
    return RIGHT.at((lo + hi) / 2)


STAR_BAR_WEDGE = 0.4    # (unused since 2026-10-07: the bar is straight, see STAR_BAR_NAME)

# WoR's star-progress bar and song progress line (uidesc_star_meter, WoR drums clip 2026-10-07): a straight gold bar in
# the score box slot with a white glowing dot at its tip (HUD_star_lead = hud_progression_bar_lead, Add), and above
# the box a thin cyan line on a dark track (hud_song_progression_back) growing with the song, same dot at its tip.
# The DE drives the bar's Scale (star_filler_scale) and the line's dims (songtime_fg = songtime_bg width x completion);
# the HUD fixes plugin moves the two dots to the tips every frame and animates the star's fire glow.
STAR_BAR_NAME = 'WoR_HUD_star_bar'        # soft-edged strip (hud_progression_bar_lead's vertical profile)
STAR_BAR_H = 2.1                           # bar height / slot height
STAR_LEAD_NAME = 'WoR_HUD_star_lead'
COMET_HEAD = 0.5                           # where the ball sits in its texture (64 x 16): centred, no tail (WoR's dot is an aura ball)
STAR_LEAD_S = 1.1                          # ball sprite scale (canvas px per texel); user 2026-10-07: 1.5 was too big
PROG_LEAD_S = 1.1
# 2026-10-31 (user: thicker tip balls): WoR's ball measured on the clip is 12 x 8 canvas (core), ours 7.7 x 6.6 at 1.1,
# so both sprites stretch to (1.7, 1.3); the plugin's tip offset keeps STAR_LEAD_S (zero with the ball centred)
LEAD_SCALE = (1.7, 1.3)
STAR_LEAD_RGB = (255, 255, 255)            # tail colours (clip: gold trail on the star bar, steel blue on the song line)
PROG_LEAD_RGB = (255, 255, 255)           # both bars use the same white ball
PROG_FILL_NAME = 'WoR_HUD_prog_fill'
PROG_TICK_NAME = 'WoR_HUD_prog_tick'          # same strip, own name: the plugin finds the fill by its texture
PROG_BACK_NAME = 'WoR_HUD_prog_back'
PROG_LEAD_NAME = 'WoR_HUD_prog_lead'
PROG_ROW = 30.0                            # score box texture row of the line's centre (clip: 0.22 x the bar-to-box-top distance above the box top)
PROG_H = 4.5                               # line height (score box texture rows)
PROG_BACK_H = 16.0                         # dark track sprite height (rows); its art is the middle of a 256 x 16 texture
PROG_RGBA = (77, 105, 147, 255)   # compare_wor 2026-10-28: (103,144,176) showed (118,159,188); WoR (92,120,159)
#          # the song line's steel blue (clip (99,120,159) .. (122,167,198) next to the dot)
STAR_FIRE_K = 1.28                         # glow size: WoR's halo bleeds well past the outline
STAR_SHINE_A = (0.45, 0.0)  # user 2026-10-07: back to the v0.40 star (was (0.7, 0.4) + fire glow)               # additive copies of the gold outline (WoR's solid, hot edge): alpha, 2nd copy
STAR_FIRE_FRAMES = 24                      # WoR FC_GLOW: band_HUD_gold_star_glow under Fire_2D noise, looped
STAR_FIRE_FPS = 20.0   # WoR's UI fire loops run at 20 fps
STAR_FIRE_NAMES = [f'WoR_HUD_starfire_{i:02d}' for i in range(STAR_FIRE_FRAMES)]
STAR_FIRE_ALPHA = (0.95, 0.3, 1.1)        # base, pulse amplitude, pulse Hz (clip: ~1 Hz glow swell)


SCORE_SLOT_ROWS = (75, 81)  # rows of the star-progress slot hole in the score box texture (512x128, alpha < 60)


def star_slot_rows():
    """Canvas y of the star-progress slot hole's top and bottom (score box texture rows SCORE_SLOT_ROWS)."""
    return tuple(SCORE_C[1] + (r - 64) * SCORE_K for r in SCORE_SLOT_ROWS)


def star_slot_centre():
    top, bottom = star_slot_rows()
    return (top + bottom) / 2


def star_slot_height():
    top, bottom = star_slot_rows()
    return bottom - top


PROG_LEFT_EXT, PROG_RIGHT_EXT = -4.0, 0.0    # the track spans the VISIBLE gold star bar exactly (both ends aligned; user 2026-10-09):
                                              # the box art hides the bar's first 4 canvas units, and the line ends where the bar ends


PROG_HALF_W = 3.0           # canvas units: width of the black 50% tick
PROG_FILL_INSET = 1.0       # canvas units: the blue fill starts this far right of the track's start (user 2026-10-09: ~2 px)


PROG_BACK_ART = (26, 233)       # first / last opaque column of the 256-wide track texture


def prog_back_w():
    return prog_w() * 256 / (PROG_BACK_ART[1] - PROG_BACK_ART[0] + 1)


def prog_w():
    """Full width of the song progress line (the box's width: both ends as in the WoR clip)."""
    return 306 * K0 * SCORE_X_K + PROG_LEFT_EXT + PROG_RIGHT_EXT


def prog_x():
    return sx(add(sm(2.733, 35.653), scale((-171.40, -4.25), K0)))[0] - PROG_LEFT_EXT


def prog_y():
    return SCORE_C[1] + (PROG_ROW - 64) * SCORE_K


def band_meter():
    # WoR star_meter: star_meter_container centre sc; star frame / overlay / number / filler relative to it
    sc = sm(2.733, 35.653)
    sc_star = add(sx(sc), STAR_SHIFT)      # the star rides on the stretched box's star holder
    SOV = (57.0 + STAR_OVERLAY_PX) / 57.0  # gold outline growth factor
    star = add(sc_star, scale((164.83, -29.77), K0))
    overlay = add(sc_star, scale((165.368, -31.2023), K0))
    filler_l = sx(add(sc, scale((-171.40, -4.25), K0)))
    s_box = add(sm(8.209, 75.272), STREAK_SHIFT)      # streak sprite centre (scale 0.9 in the frame)
    segs = sp_segments()
    sk = K0 * 0.9                                      # streak sprite scale on the canvas
    # the note streak shows from 10 on (user 2026-11-06): hidden here, WoR_HUD_HUD_attach_widget_band_meter (wor_band.py)
    # attaches a conditional widget on the DE's streak value that sets streak_alpha 1 from 10 (vocals: 100, the DE
    # counts a vocalist's streak x10)
    streak = E('streak', 'ContainerElement', just=(-1, -1), z=3.0, alpha=0.0, children=[
        E('streak_box', 'SpriteElement', pos=s_box, dims=(256, 64), scale=(sk, sk), z=3.0,
          rgba=STREAK_TINT, texture='WoR_HUD_streak'),
        E('streak_number', 'TextBlockElement', pos=add(s_box, scale((STREAK_RIGHT, STREAK_TEXT_Y), sk), (0.0, STREAK_DY)),
          dims=(300, 100), just=(1, 0), scale=(sk * STREAK_NUM_K * STREAK_KX, sk * STREAK_NUM_K), z=STREAK_NUM_Z,
          rgba=STREAK_NUM_RGBA, font=SCORE_FONT, text='c6081e83', shadow=False),   # 2.16: polish 4.18
        E('streak_front', 'SpriteElement', pos=add(s_box, scale((3.268, 2.816), sk)), dims=(256, 64),
          scale=(sk, sk), z=3.4, rgba=STREAK_TINT, texture='WoR_HUD_streak_front'),
    ])
    box_tl = (SCORE_C[0] - 256 * SCORE_K, SCORE_C[1] - 64 * SCORE_K)
    star_k = SCORE_K * STAR_K
    root = E('meter_container', 'ContainerElement', dims=(1280, 720), just=(-1, -1), children=[
        # score box: star-progress fill behind the box art, black slot behind both, glass front over the score
        # GH5's wedge-shaped bar: an anti-aliased wedge texture fitted to the slot hole, stretched by the DE's scale
        E('star_filler', 'SpriteElement', pos=(filler_l[0], star_slot_centre()), dims=(306 * K0 / 0.7 * SCORE_X_K,
          star_slot_height() * STAR_BAR_H), just=(-1, 0), scale=(0.7, 1.0), z=4.0, rgba=STAR_BAR_RGBA,
          texture=STAR_BAR_NAME),
        E('star_lead', 'SpriteElement', pos=(filler_l[0], star_slot_centre()), dims=(64, 16),
          scale=LEAD_SCALE, z=7.5, alpha=0.0, texture=STAR_LEAD_NAME, blend='Add'),
        # song progress: the DE sets songtime_fg's dims to songtime_bg's width x completion (script dadb0cff)
        # the track's visible art (texture columns PROG_BACK_ART) covers exactly the line's span
        E('prog_back', 'SpriteElement', pos=(prog_x() + prog_w() / 2 - prog_back_w() * ((PROG_BACK_ART[0] + PROG_BACK_ART[1] + 1) / 2 - 128) / 256,
          prog_y()), dims=(prog_back_w(), PROG_BACK_H * SCORE_K),
          z=4.0, texture=PROG_BACK_NAME),
        E('songtime_bg', 'SpriteElement', pos=(prog_x() + PROG_FILL_INSET, prog_y() - PROG_H * SCORE_K / 2), dims=(prog_w() - PROG_FILL_INSET, PROG_H * SCORE_K),
          just=(-1, -1), z=4.05, texture=BLANK),
        E('songtime_fg', 'SpriteElement', pos=(prog_x() + PROG_FILL_INSET, prog_y() - PROG_H * SCORE_K / 2), dims=(0.0, PROG_H * SCORE_K),
          just=(-1, -1), z=4.1, rgba=PROG_RGBA, texture=PROG_FILL_NAME, blend='Add'),
        # WoR's 50% mark: a plain black tick across the line at its midpoint (user 2026-10-09), over the fill
        E('prog_half', 'SpriteElement', pos=(prog_x() + PROG_FILL_INSET + (prog_w() - PROG_FILL_INSET) / 2, prog_y()),
          dims=(PROG_HALF_W, PROG_H * SCORE_K * 1.3), z=4.15, rgba=(0, 0, 0, 255), texture=PROG_TICK_NAME),
        E('prog_lead', 'SpriteElement', pos=(prog_x() + PROG_FILL_INSET, prog_y()), dims=(64, 16),
          scale=LEAD_SCALE, z=4.2, alpha=0.0, texture=PROG_LEAD_NAME, blend='Add'),
        E('score_back', 'SpriteElement', pos=SCORE_C, dims=(512, 128), scale=(SCORE_K * SCORE_X_K, SCORE_K), z=5.0,
          rgba=SCORE_TINT, texture='WoR_HUD_score_box'),
        E('Score', 'TextBlockElement',
          pos=add(box_tl, scale((315.151, 44.783), SCORE_K), SCORE_TEXT_SHIFT, (0.0, (1.0 - SCORE_TEXT_K) * 8.5)),
          dims=(536, 65), just=(1, -1),
          scale=(0.386667 * SCORE_K * SCORE_TEXT_KX * SCORE_TEXT_K, 0.386667 * SCORE_K * SCORE_TEXT_KY * SCORE_TEXT_K),
          z=6.0, font=SCORE_FONT, text='0x00000000', shadow=False),
        E('score_front', 'SpriteElement', pos=sx(sm(40.857, 18.429)), dims=(512, 128), scale=(SCORE_K * SCORE_X_K, SCORE_K),
          z=7.0, rgba=SCORE_TINT, texture='WoR_HUD_score_front'),
        E('band_hud_star_frame', 'SpriteElement', pos=star, dims=(128, 128), scale=(star_k, star_k), z=9.0,
          texture=BLANK),
        E('star_bg', 'SpriteElement', pos=star, dims=(128, 128), scale=(star_k, star_k), z=8.5,
          rgba=STAR_BG_RGBA, texture='WoR_HUD_star_bg'),
        E('band_hud_star_overlay', 'SpriteElement', pos=overlay, dims=(128, 128), scale=(star_k * SOV, star_k * SOV),
          z=10.0, texture='WoR_HUD_star_overlay'),
        # (v0.41's animated fire glow 'star_fire' removed 2026-10-07: back to the v0.40 star)
        E('band_HUD_gold_star_glow', 'SpriteElement', pos=add(overlay, scale((1.065, 1.123), SCORE_K)),
          dims=(128, 128), scale=(SCORE_K * 0.8 * STAR_K * SOV, SCORE_K * 0.8 * STAR_K * SOV), z=11.0, alpha=0.0,
          texture='WoR_HUD_star_glow', blend='Add'),
        E('star_meter_num', 'TextBlockElement',
          pos=add(overlay, scale((STAR_ART_C[0] - 64, STAR_ART_C[1] - 64), star_k), STAR_NUM_NUDGE),
          dims=(40, 50), just=(0, 0), scale=(K0 * STAR_NUM_K, K0 * STAR_NUM_K), z=12.0, rgba=STAR_NUM_RGBA,
          font=SCORE_FONT, text='0x4a4d8830', shadow=False),
        streak,
        E('slot_bg', 'SpriteElement', pos=sx(add(sc, scale((-13.02, -8.03), K0))),
          dims=(309, 50), scale=(K0 * SCORE_X_K, K0), z=3.9, rgba=(0, 0, 0, 255)),
        E('star_flame', 'ContainerElement', pos=add(star, (-64.0, -64.0)), dims=(4, 4), just=(-1, -1), z=13.0),
        # DE star-earned sparks: Star_Meter_Sparks01 centres them at (64,64) in this container (a 128 px star's
        # top-left in the stock layout), so the container's top-left sits 64 up and left of our star's centre
        E('star_shine', 'SpriteElement', pos=overlay, dims=(128, 128), scale=(star_k * SOV, star_k * SOV), z=10.5,
          alpha=STAR_SHINE_A[0], texture='WoR_HUD_star_overlay', blend='Add'),
        E('star_shine2', 'SpriteElement', pos=overlay, dims=(128, 128), scale=(star_k * SOV * 1.03, star_k * SOV * 1.03), z=10.55,
          alpha=STAR_SHINE_A[1], texture='WoR_HUD_star_overlay', blend='Add'),
        # tubes: drop shadow, black backing (+ gap fill) and the end balls under the art, then the art
        LEFT.sprite('rm_shadow', 'WoR_HUD_rm_base', z=2.0, rgba=(0, 0, 0, 255), alpha=RAIL_SHADOW_A, offset=RAIL_SHADOW_OFF),
        RIGHT.sprite('sp_shadow', 'WoR_HUD_sp_base', z=2.0, rgba=(0, 0, 0, 255), alpha=RAIL_SHADOW_A, offset=RAIL_SHADOW_OFF),
        LEFT.sprite('rm_back', 'WoR_HUD_rm_base', z=2.0, rgba=(0, 0, 0, 255)),
        RIGHT.sprite('sp_back', 'WoR_HUD_sp_base', z=2.0, rgba=(0, 0, 0, 255)),
        *[E(f'{t}_void' + (f'{n}' if n else ''), 'SpriteElement', pos=c, dims=(64, 64),
            scale=(VOID_D / 64.0, VOID_D / 64.0), z=2.0, rgba=(0, 0, 0, 255), alpha=VOID_A, texture='WoR_HUD_void')
          for t, c in tube_void_centres() for n in range(VOID_STACK)],
        *[e for i, g in enumerate(RAIL_GAP_FILL) for e in (
            LEFT.sprite(f'rm_gap{i}', 'WoR_HUD_rm_base', z=2.0, rgba=(0, 0, 0, 255), offset=rot((g, 0.0), LEFT.rot)),
            RIGHT.sprite(f'sp_gap{i}', 'WoR_HUD_sp_base', z=2.0, rgba=(0, 0, 0, 255), offset=rot((-g, 0.0), RIGHT.rot)))],
        LEFT.sprite('lights_bg', 'WoR_HUD_rm_base', z=2.0, rgba=RAIL_TINT_L),
        LEFT.sprite('red_light', 'WoR_HUD_rm_red', z=2.5, blend='Add'),
        LEFT.sprite('yellow_light', 'WoR_HUD_rm_yellow', z=2.5, blend='Add'),
        LEFT.sprite('green_light', 'WoR_HUD_rm_green', z=2.5, blend='Add'),
        RIGHT.sprite('sp_base', 'WoR_HUD_sp_base', z=3.0, rgba=RAIL_TINT_R),
        *segs,
        *sp_effect_sprites(),
        E('sp_marker', 'SpriteElement', pos=sp_marker_pos(), dims=(64, 64),     # GH5's half divider
          scale=(RAIL_SX * 1.1 * SP_MARKER_K, RAIL_SX * 1.1 * SP_MARKER_K), rot=SP_MARKER_ROT, z=3.9,
          rgba=SP_MARKER_RGBA, alpha=SP_MARKER_A, texture='WoR_HUD_needle'),
        graveyard('grave', [
            dummy('Needle'), dummy('glow'),
            dummy('HUD_meter_green_bg'), dummy('HUD_meter_yellow_bg'), dummy('HUD_meter_red_bg'),
            dummy('secondary_bulbs', 'ContainerElement'), dummy('streak_anim_sink', 'ContainerElement'),
            dummy('star_num_rgba_sink', 'TextBlockElement'), dummy('star_filler_rgba_sink')]),
    ])
    props = [('score_text', 'Score', 'text'), ('needle_rot_angle', 'Needle', 'rot_angle'),
             ('Needle_pos', 'Needle', 'Pos'),
             ('green_light_alpha', 'green_light', 'alpha'), ('yellow_light_alpha', 'yellow_light', 'alpha'),
             ('red_light_alpha', 'red_light', 'alpha'), ('streak_number_text', 'streak_number', 'text'),
             ('streak_alpha', 'streak', 'alpha')]
    props += [(f'glow{i}_texture', f'sp_seg{i}', 'texture') for i in range(SP_SEGMENTS)]
    props += [(f'glow{i}_scale', f'sp_seg{i}', 'Scale') for i in range(SP_SEGMENTS)]
    props += [('hud_meter_green_bg_alpha', 'HUD_meter_green_bg', 'alpha'),
              ('hud_meter_yellow_bg_alpha', 'HUD_meter_yellow_bg', 'alpha'),
              ('hud_meter_red_bg_alpha', 'HUD_meter_red_bg', 'alpha'),
              ('star_meter_num_text', 'star_meter_num', 'text'),
              ('band_hud_star_frame_rgba', 'band_hud_star_frame', 'rgba'),
              ('star_filler_scale', 'star_filler', 'Scale'), ('star_filler_rgba', 'star_filler_rgba_sink', 'rgba'),
              ('star_meter_num_rgba', 'star_num_rgba_sink', 'rgba'),   # calibration 2026-10-28: the DE's pale colours go to sinks
              ('band_hud_star_overlay_rgba', 'band_hud_star_overlay', 'rgba'),
              ('band_hud_gold_star_glow_alpha', 'band_HUD_gold_star_glow', 'alpha')]
    aliases = [('alias_glow', 'glow'), ('alias_streak', 'streak_anim_sink'), ('0x80a7370b', 'songtime_bg'),
               ('e4cbf20f', 'songtime_fg'), ('alias_secondary_bulbs', 'secondary_bulbs'),
               ('alias_HUD_meter_red_bg', 'HUD_meter_red_bg'), ('alias_star_flame', 'star_flame')]
    return desc('wor_band_meter_1g_ghwor', rail_z(lift(add_outer_shadows(root))), props, aliases)


# ---------------------------------------------------------------- multiplier badge (player_meter)
# GH3:WoR multiplier image (HUD_score_nixie_*, cropped to 160x144): a stick at 28.87 deg from vertical ending at
# BADGE_STICK_END, and the badge disc beside it. The stick continues the star power tube upward (behind the highway);
# the streak lights sit on the stick.
BADGE_TEX = (256, 256)           # power of two: other sizes get padded by the converter
BADGE_STICK_END = (69.0, 110.0)  # crop px: bottom of the stick = top of the star power tube
BADGE_STICK_ANGLE = -28.87
BADGE_K = 0.7                    # canvas units per crop px
RAIL_TOP_D = 252.0               # texture px along the tube where the stick takes over (tube top)
BADGE_TUCK = 5.0                 # towards the highway
BADGE_SHIFT = (-4.05, -19.87)
LIGHT_SHIFT = (-4.05, -19.87)    # the streak marks sit inside the badge art's holder bar
# GH3:WoR career_hud_2d_elements light positions in badge-crop px (light0 = lowest); each image holds 2 of 10 marks
LED_CROP = [(58.0, 80.0), (48.0, 63.0), (38.0, 46.0), (28.0, 29.0), (18.0, 12.0)]
# 2.04 (user 2026-11-10: "the streak meters (xN boxes) on highways for 3 players are tilted"; mock_vocal_fixes_v1 B
# approved): every badge image is cut in two, the stick (the same in all eight images: MULT_STICK) and the ring with
# its short arm (the badge, which takes the DE's multiplier textures). Both turn with the rail; on the band highways
# (wor_mp.mult_desc) the ring turns back by the rail map's rotation, about the stick's end (its anchor), so it stands
# upright like WoR's while the stick and the lights stay along the rail
BADGE_RING = (113.5, 96.5, 41.0)           # ring centre (crop px) and the rim's outer radius + 1 (wor_battle.VISOR_RING)
BADGE_ARM = (50, 101, 84, 126)             # the short arm joining the ring to the stick's end (wor_battle.VISOR_ARM)
MULT_STICK = 'WoR_HUD_mult_stick'


def badge_masks(size):
    """(ring + arm, stick) masks of a badge image (`size` px, the art at the top left), hard-edged so the two halves
    add up to the whole image"""
    import numpy as np
    ya, xa = np.mgrid[0:size[1], 0:size[0]]
    x0, y0, x1, y1 = BADGE_ARM
    ring = (np.hypot(xa - BADGE_RING[0], ya - BADGE_RING[1]) <= BADGE_RING[2]) |         ((xa >= x0) & (xa <= x1) & (ya >= y0) & (ya <= y1))
    return ring, ~ring


def split_badge(path, stick_out=None):
    """keep only the ring + arm in the badge png at `path`; the stick part saved as `stick_out` when given"""
    import numpy as np
    from PIL import Image
    im = np.asarray(Image.open(path).convert('RGBA')).copy()
    ring, stick = badge_masks((im.shape[1], im.shape[0]))
    if stick_out:
        st = im.copy()
        st[..., 3] = np.where(stick, st[..., 3], 0)
        Image.fromarray(st).save(stick_out)
    im[..., 3] = np.where(ring, im[..., 3], 0)
    Image.fromarray(im).save(path)


def badge_point(top, turn, q):
    """Canvas point of badge-crop pixel q (the image is anchored at its stick end on `top`, turned, scaled)."""
    v = ((q[0] - BADGE_STICK_END[0]) * BADGE_K, (q[1] - BADGE_STICK_END[1]) * BADGE_K)
    return add(top, rot(v, turn))


def player_meter():
    top = add(RIGHT.at(RAIL_TOP_D), rot((-BADGE_TUCK, 0.0), RIGHT.angle))
    badge = add(top, BADGE_SHIFT, (-G1[0], -G1[1]))
    turn = RIGHT.angle - BADGE_STICK_ANGLE          # align the image's stick with the tube
    just = (2 * BADGE_STICK_END[0] / BADGE_TEX[0] - 1, 2 * BADGE_STICK_END[1] / BADGE_TEX[1] - 1)
    leds = [E(f'light{i}', 'SpriteElement', pos=add(badge_point(top, turn, q), LIGHT_SHIFT, (-G1[0], -G1[1])),
              dims=(32, 32), scale=(BADGE_K, BADGE_K), rot=turn, z=6.5, texture=LIGHT_MARKER)
            for i, q in enumerate(LED_CROP)]
    root = E('container', 'ContainerElement', dims=(1280, 720), just=(-1, -1), children=[
        E('nixie_stick', 'SpriteElement', pos=badge, dims=BADGE_TEX, just=just, scale=(BADGE_K, BADGE_K), rot=turn,
          z=6.0, texture=MULT_STICK),
        E('nixie', 'SpriteElement', pos=badge, dims=BADGE_TEX, just=just, scale=(BADGE_K, BADGE_K), rot=turn, z=6.0,
          texture='WoR_HUD_mult_1'),
        *leds,
        dummy('note_streak', 'TextBlockElement'), dummy('mult_bg'), dummy('nixie_rgba_sink'),
        *[dummy(f'glow{i}') for i in range(3)],
    ])
    props = [('note_streak_text', 'note_streak', 'text')]
    props += [(f'light{i}_texture', f'light{i}', 'texture') for i in range(5)]
    for i in range(3):
        props += [(f'glow{i}_texture', f'glow{i}', 'texture'), (f'glow{i}_scale', f'glow{i}', 'Scale')]
    props += [('nixie_texture', 'nixie', 'texture'), ('mult_bg_alpha', 'mult_bg', 'alpha'),
              ('nixie_rgba', 'nixie_rgba_sink', 'rgba')]
    return desc('wor_mult_1g_ghwor', rail_z(lift(root)), props)


# ---------------------------------------------------------------- sliding rock needle (BAND_side_meter)
def needle_anchor_scale():
    """Anchor scale that stretches the DE's needle path onto the left tube's LED span."""
    a, b = LEFT.at(NEEDLE_H0), LEFT.at(NEEDLE_H2)
    return ((b[0] - a[0]) / DE_NEEDLE_END[0], (b[1] - a[1]) / DE_NEEDLE_END[1])


def side_meter():
    ax, ay = needle_anchor_scale()
    anchor = add(LEFT.at(NEEDLE_H0), (-G1[0], -G1[1]))
    nd = 40.0                    # needle size on screen (WoR's glowing slider)
    needle = E('side_meter_needle', 'SpriteElement', dims=(nd / ax, nd / ay), just=(0, 0), z=20.0,
               rot=LEFT.angle, texture='WoR_HUD_needle_glow', blend='Add')
    root = E('side_meter_band', 'ContainerElement', dims=(1280, 720), just=(-1, -1), children=[
        # the DE drives an invisible stand-in (needle_src); the HUD fixes plugin places the visible needle from it on
        # the WoR LED stops (wor_1g.needle_knots) every frame, so the DE never overwrites the shown position
        E('needle_anchor', 'ContainerElement', pos=anchor, just=(-1, -1), scale=(ax, ay), z=20.0, children=[
            E('needle_src', 'SpriteElement', dims=(4, 4), just=(0, 0), z=20.0, alpha=0.0, texture='WoR_HUD_blank'),
            needle]),
        E('side_meter_red_ON', 'SpriteElement', pos=add(LEFT.pos, (-G1[0], -G1[1])), dims=(64, 256),
          just=(0, 1), scale=(LEFT.sx, RAIL_SY), rot=LEFT.rot, z=19.0, alpha=0.0, texture='WoR_HUD_rm_red',
          blend='Add'),
        *[dummy(f'side_meter_{c}_ON') for c in ('yellow', 'green')],
        dummy('side_meter_red_glow'),
    ])
    props = [('side_meter_needle_pos', 'needle_src', 'Pos'),
             ('side_meter_needle_scale', 'needle_src', 'Scale'),
             ('SIDE_meter_red_ON_alpha', 'side_meter_red_ON', 'alpha'),
             ('SIDE_meter_green_ON_alpha', 'side_meter_green_ON', 'alpha'),
             ('SIDE_meter_yellow_ON_alpha', 'side_meter_yellow_ON', 'alpha'),
             ('SIDE_meter_red_ON_rgba', 'side_meter_red_ON', 'rgba'),
             ('side_meter_red_glow_rgba', 'side_meter_red_glow', 'rgba')]
    return desc('wor_side_meter_ghwor', rail_z(lift(root)), props)


# ---------------------------------------------------------------- the 1-guitar layout
def layout(no_messages=True):
    """The 1-guitar layout. no_messages: GH5 shows no in-play text (Hot Start, note streaks) and no streak flame
    burst; the DE still creates them, inside 'message' / 'hud_message_fire', so those containers are drawn at alpha 0
    (a container's alpha multiplies into its children). The mod ships the no-messages look (merged 2026-10-06)."""
    hide = 0.0 if no_messages else 1.0
    off = (0.0, 0.0)   # content is authored g1-relative
    g1 = E('g1', 'ContainerElement', pos=G1, just=(-1, -1), z=2.0, children=[
        E('player_meter', 'descinterface', pos=off, just=(-1, -1), z=2.0, desc='wor_mult_1g_ghwor'),
        E('message', 'ContainerElement', pos=(50, -140), dims=(600, 50), just=(0, -1), z=0.02, alpha=hide),
        E('Star_Power', 'descinterface', pos=(-422.038, -69.0104), dims=(698.071, 339.475), just=(-1, -1),
          scale=(0.8, 0.8), z=2.0, hidden=True, desc='star_power_1g', autosize=True),
        E('hud_message_fire', 'descinterface', dims=(300, 400), just=(0, 1), anchor=(0, 1), z=0.01, alpha=hide,
          desc='hud_message_fire', autosize=True),
        E('BAND_side_meter', 'descinterface', pos=off, just=(-1, -1), z=3.0, desc='wor_side_meter_ghwor'),
    ])
    root = E('hud_container', 'ContainerElement', just=(-1, -1), children=[
        g1,
        E('band_meter', 'descinterface', just=(-1, -1), z=1.0, desc='wor_band_meter_1g_ghwor'),
    ])
    aliases = [('alias_g1', 'g1'), ('alias_band_meter', 'band_meter'),
               ('alias_hud_message_fire_p1', 'hud_message_fire'), ('alias_g1_side_meter', 'BAND_side_meter')]
    return desc('hud_1g_ghwor', root, aliases=aliases)


def all_descs():
    return [layout(), band_meter(), player_meter(), side_meter()]


# ---------------------------------------------------------------- shipped textures
# mod texture name -> WoR png name (z_in_game, else ui_shared) or a full path
TEXTURES = {
    'WoR_HUD_score_front': 'band_HUD_star_score_meter_front',
    'WoR_HUD_streak': 'streak',
    'WoR_HUD_streak_front': 'streak_front',
    'WoR_HUD_star_frame': 'band_HUD_gold_star_frame',
    'WoR_HUD_star_bg': 'band_HUD_silver_star_frame',   # its grey radial centre is GH5's star background gradient
    'WoR_HUD_star_overlay': 'band_HUD_gold_star_overlay',
    'WoR_HUD_star_glow': 'band_HUD_gold_star_glow',
    'WoR_HUD_cap': 'Sidebar_Base_cap',
    'WoR_HUD_sp_base': 'SP_Base',
    'WoR_HUD_sp_fill': 'SP_Fill01',
    'WoR_HUD_needle': 'SB_TubeNeedle01',
    'WoR_HUD_needle_glow': 'SB_Tubeglow01',
    'WoR_HUD_void': paths.wor('circle_png', 'circle_gradient_64.png'),   # WoR global_textures
}
# Multiplier images: (theme texture name, GH3:WoR source). Normal x1..x4, star power x2..x8.


# The score box (user 2026-10-26, mock docs/mocks/mock_vocals_v4.jpg): a thicker, lighter rim and a blacker inside,
# like WoR's on screen. Edits of the shipped pngs (build.py ship), every mode (the note streak box is left alone).
SCORE_INSIDE_K = 0.45           # the housing's dark inside (33, 36, 33) times this
SCORE_RIM_GROW = 2              # rim texels added on each side
SCORE_RIM_LIFT = (1.6, 40)      # rim colour = old * a + b
SCORE_GLASS_DARK = 70.0         # glass texels darker than this (mean rgb) lose alpha in proportion (calibration 2026-10-28)


def _score_box_edit(p):
    import numpy as np
    from PIL import Image
    im = Image.open(p).convert('RGBA')
    a = np.asarray(im).astype(np.float32)
    lum = a[..., :3].mean(axis=2)
    inside = (a[..., 3] > 200) & (lum < 70)
    inside[:, 345:] = False                        # the star holder stays (the gold star covers it)
    a[inside, :3] *= SCORE_INSIDE_K
    Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA').save(p)


def _score_front_edit(p):
    import numpy as np
    from PIL import Image, ImageFilter
    im = Image.open(p).convert('RGBA')
    a = np.asarray(im).astype(np.float32)
    rim = a[..., 3] > 200
    grown = np.asarray(Image.fromarray((rim * 255).astype('uint8')).filter(
        ImageFilter.MaxFilter(2 * SCORE_RIM_GROW + 1))) > 0
    # new rim texels take the nearest rim colour (the max of the neighbourhood), then the whole rim is lifted
    rgb = Image.fromarray(np.where(rim[..., None], a[..., :3], 0).astype('uint8'), 'RGB').filter(
        ImageFilter.MaxFilter(2 * SCORE_RIM_GROW + 1))
    a[grown & ~rim, :3] = np.asarray(rgb).astype(np.float32)[grown & ~rim]
    a[grown & ~rim, 3] = 255
    k, b = SCORE_RIM_LIFT
    a[grown, :3] = a[grown, :3] * k + b
    # 2026-10-28 colour calibration (WoR video vs DE): the glass's near-black inside (alpha 12-28%) dimmed the score
    # digits and the star bar under it by ~17%; WoR's glass shows only its highlights, so dark texels fade out
    inner = ~grown
    lum = a[..., :3].mean(-1)
    a[inner, 3] *= np.clip(lum[inner] / SCORE_GLASS_DARK, 0.0, 1.0)
    _glass_shift(a, SCORE_GLASS_WIN, -SCORE_DY / SCORE_K, SCORE_GAIN)      # 2.16 (polish 4.17)
    Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA').save(p)


def _glass_shift(a, win, d, gain=1.0):
    """2.16: a glass (straight RGBA float, 0..255) over digits moved d texels up: in win (rows y0..y1, columns x0..x1)
    each texel lets the digits through as the glass d rows lower did before the move, x gain (the digits' light =
    255 (1 - alpha)), and keeps the light it adds over the empty window (rgb x alpha). Rim texels (alpha >= 0.6, here
    or d rows lower) stay as they are."""
    import numpy as np
    y0, y1, x0, x1 = win
    al = a[..., 3] / 255.0
    ys = np.arange(y0, y1)
    for x in range(x0, x1):
        src = np.interp(ys + d, np.arange(a.shape[0]), al[:, x])
        here = al[y0:y1, x]
        ok = (here < 0.6) & (src < 0.6) & (np.interp(ys + d, np.arange(a.shape[0]), (al[:, x] >= 0.6).astype(float)) == 0)
        new = np.clip(1.0 - gain * (1.0 - src), 0.0, 1.0)
        for k in np.nonzero(ok)[0]:
            y = y0 + k
            if new[k] > 1e-3:
                a[y, x, :3] = np.clip(a[y, x, :3] * here[k] / new[k], 0, 255)
            a[y, x, 3] = new[k] * 255.0


def _streak_front_edit(p):
    """2.16 (polish 4.18): the streak glass over its digit window lets the moved digits through as before the move"""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
    _glass_shift(a, STREAK_GLASS_WIN, -STREAK_DY / (K0 * 0.9))
    Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA').save(p)


ART_EDITS = {'WoR_HUD_score_box': _score_box_edit, 'WoR_HUD_score_front': _score_front_edit,
             'WoR_HUD_streak_front': _streak_front_edit}
MULT_NORMAL = [('WoR_HUD_mult_1', 'HUD_score_nixie_1a'), ('WoR_HUD_mult_2', 'HUD_score_nixie_2a'),
               ('WoR_HUD_mult_3', 'HUD_score_nixie_3a'), ('WoR_HUD_mult_4', 'HUD_score_nixie_4a')]
MULT_SP = [(f'WoR_HUD_mult_sp{n}', f'HUD_score_nixie_{n}b') for n in (2, 4, 6, 8)]
# Note-streak lights: GH3:WoR's images under the DE's own names (state 0/1/2 x base/green/purple/blue). The DE script
# hard-codes these names and shares the base set between x1 and x2, and the stock z_in_game textures shadow them
# from the 2nd song on. The HUD fixes plugin (plugin/) switches our widgets to the unique WoR_HUD_light_* names
# below, with WoR's x1 pink; without the plugin the DE keeps using the stock names.
STREAK_LIGHTS = [f'HUD_score_light_{st}{c}' for st in range(3) for c in ('', '_green', '_purple', '_blue')]
LIGHT_SETS = ('_pink', '', '_green', '_purple', '_blue')     # plugin order: x1, x2, x3, x4, star power
OWN_LIGHTS = {f'WoR_HUD_light_{st}{c}': f'HUD_score_light_{st}{c}' for st in range(3) for c in LIGHT_SETS if c != '_pink'}
PINK_TINT = (255, 180, 180)          # WoR's x1 colour (hud_widgets combolights led_colors)
PINK_LIGHTS = {f'WoR_HUD_light_{st}_pink': f'HUD_score_light_{st}' for st in range(3)}   # off state stays grey
LIGHT_MARKER = 'WoR_HUD_light_0'     # the light elements' starting texture: the plugin recognises our widgets by it

# WoR's highway border (z_in_game basic_gems 388dd606: thick dark bevel + thin inner rail), shipped in a copy of the
# WoR gem pak (the game reads the theme's border texture, key 18f90ff6, before the theme pak loads). Needs
# GemTheme=ghwor. The DE stretches it across its sidebar sprite (sidebar_x_scale) and offsets it (~1 unit = 1 px).
BORDER_SRC = paths.wor('basic_gems_png', '388dd606.png')
BORDER_TEX_NAME = 'WoR_HUD_border'
BORDER_GEM_PAK = 'gems_ghwor_hud'
# The border must exist whatever gem theme is selected (the game resolves it from the gem pak loaded before the
# HUD pak): every stock gem theme's pak link is repointed to a copy with the border added (user report 2026-10-09:
# WoR border missing with another gem theme). (link key, DE pak, our copy, extra WoR bolt)
BORDER_GEM_PAKS = (('8a5ce489', 'gems_ghwor', 'gems_ghwor_hud', True),
                   ('5f672e05', 'gems_gh3', 'gems_gh3_hud', False),
                   ('b348ac85', 'gems_ghwt', 'gems_ghwt_hud', False),
                   ('1065d6eb', 'gems_flat', 'gems_flat_hud', False))
# the star power strike on the gem (phrase complete): WoR's Tesla arc in the DE's bolt texture layout (big_lighning01: 8 vertical
# cells of 128 x 512, material sys_Big_Bolt01, 15 fps). It rides in the WoR gem pak under the stock texture's own key, so the
# material needs no change; the sprite is already 6 x 3 like WoR's.
BOLT_KEY = 0x9d12571c                # checksum of tex\models\highway\big_lighning01.dds
BOLT_SRC = paths.wor('basic_gems_png', '0c30522c.png')
BORDER_X_SCALE = 2.6
BORDER_OFFSET = 17.4
# the border ends a few px above the highway's end (user 2026-10-22: a gap where two highways meet at the screen's
# bottom): moved down by this much (the theme offsets are x, y; ~1 unit = 1 px)
BORDER_DY = 4.0


def bake_screen_needle(fill, needle_rgba, rot_deg=None, scale=None, iters=3, shift=(0.0, 0.0)):
    """The fill-top cap needle (drawn like the half divider: rotation SP_MARKER_ROT, scale (k*SP_NEON_X_K, k)) as it
    appears ON SCREEN at the fill's bottom edge, baked into the star power fill texture (64x256, drawn through RIGHT:
    mirrored x scale and the rail rotation). Each fill texel is mapped to the canvas, then through the inverse of the
    needle sprite's transform into the needle texture; the needle is slid along the tube axis until its lowest point
    lies on the fill's last row. Returns the composited fill (PIL RGBA)."""
    import numpy as np
    from PIL import Image
    k = RAIL_SX * 1.1 * SP_MARKER_K
    sxn, syn = scale if scale else (k * SP_NEON_X_K, k)
    rn = math.radians(SP_MARKER_ROT if rot_deg is None else rot_deg)
    nd = np.asarray(needle_rgba.convert('RGBA')).astype(float)
    fa = np.asarray(fill.split()[3])
    rows = np.where(fa.max(1) > 128)[0]
    yb = int(rows[-1])
    cx = TEX_CENTER[0] + TEX_CENTER[1] * yb
    C = RIGHT.tex((cx, yb))

    def render(C, ss=3):
        out = np.zeros((256, 64, 4))
        for sy_ in range(ss):
            for sx_ in range(ss):
                ys, xs = np.mgrid[0:256, 0:64].astype(float)
                qx, qy = xs + (sx_ + 0.5) / ss, ys + (sy_ + 0.5) / ss
                dx, dy = (qx - 32.0) * RIGHT.sx, (qy - 256.0) * RAIL_SY
                a = math.radians(RIGHT.rot)
                px = RIGHT.pos[0] + dx * math.cos(a) - dy * math.sin(a) - C[0]
                py = RIGHT.pos[1] + dx * math.sin(a) + dy * math.cos(a) - C[1]
                ux = px * math.cos(rn) + py * math.sin(rn)          # inverse rotation
                uy = -px * math.sin(rn) + py * math.cos(rn)
                nx, ny = ux / sxn + 32.0, uy / syn + 32.0
                ix, iy = np.floor(nx).astype(int), np.floor(ny).astype(int)
                inside = (ix >= 0) & (ix < 64) & (iy >= 0) & (iy < 64)
                ixc, iyc = np.clip(ix, 0, 63), np.clip(iy, 0, 63)
                out += np.where(inside[..., None], nd[iyc, ixc], 0.0)
        return out / (ss * ss)

    for _ in range(iters):
        arc = render(C)
        hit = np.where(arc[..., 3] > 128)
        if len(hit[0]) == 0:
            break
        low = int(hit[0].max())                      # the arc's lowest texture row
        d = yb - low                                 # rows to move it down (texture y grows downwards)
        if abs(d) < 0.5:
            break
        p1, p0 = RIGHT.tex((cx, yb)), RIGHT.tex((cx, yb - d))
        C = (C[0] + p1[0] - p0[0], C[1] + p1[1] - p0[1])
    C = (C[0] + shift[0], C[1] + shift[1])            # user 2026-10-27: 1px right, ~2px down on screen
    arc = Image.fromarray(np.clip(render(C) + 0.5, 0, 255).astype('uint8'), 'RGBA')
    out = fill.copy()
    out.alpha_composite(arc)
    return out


def edge_texture(out_png):
    """The charging fill's soft top edge (2026-10-28, user: "the trapezoid is the top edge"): drawn by the
    sp_glow_bottom sprite (normal blend, no rotation, scale (k * SP_NEON_X_K, k)) centred on the tube axis at the level.
    In the fill's on-screen colour: transparent above WoR's sloped edge line, fading in over fade_in, opaque for solid
    (the plugin's hard cut lies in there, so it vanishes), fading out over fade_out into the fill; clipped to the glass
    interior between the tube's slanted walls (width across, horizontally)."""
    import numpy as np
    from PIL import Image
    g = SP_EDGE_GEOM
    k = RAIL_SX * 1.1 * SP_MARKER_K
    sx, sy = k * SP_NEON_X_K, k
    axis = sp_wall_line()[2]                          # x shift per unit y along the glass walls (2026-11-06)
    tn = math.tan(math.radians(g['slope_deg']))
    ys, xs = np.mgrid[0:64, 0:64].astype(float)
    dx, dy = (xs + 0.5 - 32) * sx, (ys + 0.5 - 32) * sy
    across = np.abs(dx - dy * axis)
    wall = np.clip((g['width'] / 2 - across) / g['wall_soft'], 0, 1)
    v = dy - dx * tn - g.get('dome', 0.0) * (dx / (g['width'] / 2)) ** 2   # below the (domed, sloped) edge line: > 0
    sm = lambda t: t * t * (3 - 2 * t)
    up = sm(np.clip((v + g['fade_in']) / g['fade_in'], 0, 1))
    down = sm(np.clip(1 - (v - g['solid']) / g['fade_out'], 0, 1))
    alpha = np.minimum(up, down) * wall
    out = np.zeros((64, 64, 4), np.uint8)
    pk = np.array([p[0] for p in SP_EDGE_PROFILE])
    for ch in range(3):   # the fill's own colour at each point across the tube
        # interior colours only (user 2026-10-28: the wall highlight left a bright fleck where the sprite meets the wall)
        out[..., ch] = np.interp(np.clip(dx - dy * axis, -6.5, 6.5), pk, [p[ch + 1] for p in SP_EDGE_PROFILE]).astype(np.uint8)
    out[..., 3] = (alpha * 255 + 0.5).astype(np.uint8)
    Image.fromarray(out, 'RGBA').save(out_png)