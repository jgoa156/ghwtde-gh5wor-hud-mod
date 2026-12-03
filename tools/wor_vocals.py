"""Singleplayer vocals in the WoR style (user-approved mock docs/mocks/mock_vocals_v2.jpg, research
docs/research/wor_vocals_hud.md).

WoR draws the vocalist's meters as one panel on the vocal highway's top edge (uidesc_vocals_all_meters): a backing with
a blue colour stripe, the health meter (three lamps + a needle sliding with health), the multiplier ("x4" in WoR's text
font on HUD_meter_combovocal), the phrase meter box, and the star power strip lying on the highway's top line. The
geometry is the mock's (measured on the WoR video, 1280x720 canvas), every texture is WoR's own.

The DE wires a vocalist through three children of the layout's v1 container (scripts/guitar/hud/guitar_hud.qb
585-609), so the panel is three descs placed there, each answering one DE widget:
  player_meter          HUD_attach_widget_player_multiplier: semultipliernixie -> nixie_texture, from the theme's
                        vocalist arrays 112feba3 / bc95780d (our "x1".."x4" / star power "x2".."x8" images)
  BAND_top_meter        HUD_attach_widget_player_health Vocals=1: side_meter_needle_pos (0,-105)..(0,-5) for health
                        0..2, TOP_meter_red / yellow / green_ON_alpha. The needle's anchor is turned -90 deg so the
                        DE's vertical range slides it along WoR's horizontal health meter (x -55..28 meter units).
  vocal_multiplier_star HUD_attach_widget_player_star_power: setubes on starpower_amount -> glow0..2_scale. Three
                        segments of the strip, each in a container turned -90 deg so the DE's fill (its y scale) runs
                        along the strip.
The score group is the quickplay one (wor_band.score_desc) at WoR's vocals spot. The vocal highway is our copy of the
DE's vocals_highway_wtde (theme field 0x3fb45eb1), moved down to WoR's place (WoR's root is at y 32, the DE's at 0).
"""
import os

from PIL import Image

import paths
from desc_gen import E, desc

UI = os.path.join(paths.WOR_EXTRACT, 'ui_shared_png2')
ZIG = os.path.join(paths.WOR_EXTRACT, 'z_in_game_png2')
# our texture name -> WoR art
ART = {
    'WoR_HUD_v_backing': (UI, 'vocal_meter_backing'),
    'WoR_HUD_v_div': (UI, 'vocal_meter_backing_div'),
    'WoR_HUD_v_stripe': (UI, 'vocal_meter_color_stripe'),
    'WoR_HUD_v_health': (UI, 'vocal_health_meter'),
    'WoR_HUD_v_red': (UI, 'vocal_health_meter_red'),
    'WoR_HUD_v_amber': (UI, 'vocal_health_meter_amber'),
    'WoR_HUD_v_green': (UI, 'vocal_health_meter_green'),
    'WoR_HUD_v_needle': (UI, 'vocal_health_meter_needle'),
    'WoR_HUD_v_sheen': (UI, 'vocal_health_meter_sheen'),
    'WoR_HUD_v_combo': (UI, 'HUD_meter_combovocal'),
    'WoR_HUD_v_tube': (UI, 'vocal_starpower_tube'),
    'WoR_HUD_v_cap': (UI, 'vocals_meter_cap'),
    'WoR_HUD_v_ppfill': (UI, 'vocal_starpower_fill'),
    # 2026-11-10 (user: "the vocals highway border is different in WoR"): WoR's top / bottom_outline_middle texture (a
    # bright line, a thin second line under it and a soft shadow; the DE's outline_middle is one soft line)
    'WoR_HUD_v_outline': (ZIG, 'outline'),
}
OUTLINE_TEX = 'WoR_HUD_v_outline'
# WoR's lines are 1280 wide (the whole 16:9 canvas, uidesc_vocals_highway); the bright row is texel row 2 (the DE's
# outline_middle: row 6), so the sprites go 4 units down to keep the bright line where it was (mock_vocal_wor_v1 row A)
OUTLINE_W, OUTLINE_DY = 1280.0, 4.0
SP_FILL = 'WoR_HUD_v_spfill'                 # WoR's star power fill colours (SP_PROFILE), turned for the segments
SP_RGB = (0, 166, 255)                       # vocals_star_power_meter vocal_starpower_fill rgba
FRAME_BLUE = (77, 95, 153)                   # vocals_hud_rgba[band 1]: the colour stripe
# multiplier colours (vocals_multiplier, secombolights): x1..x4, and star power
MULT_RGB = {1: (255, 180, 180), 2: (243, 169, 64), 3: (128, 236, 68), 4: (175, 101, 238)}
MULT_SP_RGB = (225, 240, 150)
MULT_TEX = {n: f'WoR_HUD_vmult_{n}' for n in (1, 2, 3, 4)}
MULT_GLOSS = 66                               # the xN box's gloss: white alpha at its top edge (2.05: 120 x 0.55,
#                                               user 2026-11-10 "the gloss on top should be slightly darker")
MULT_SP_TEX = {n: f'WoR_HUD_vmult_sp{n}' for n in (2, 4, 6, 8)}
# the "xN" image (mock docs/mocks/mock_vocals_mult_v1.jpg, user 2026-10-27: "not wide enough and the colour is wrong"):
# WoR's x (~12 tall, bottom left) and digit (~20 tall, its text font 1.2 wide + numeral_A1_b at 0.3 on top) fill the
# box; pale digit with a glow in the multiplier colour, coloured x, on a dark box tinted the same way. The box is
# baked into each image (the combo sprite is hidden). (x colour, digit fill, glow, box tint), measured for x4 and x8.
MULT_STYLE = {
    1: ((235, 150, 150), (255, 228, 228), (235, 120, 120), (52, 36, 38)),
    2: ((243, 160, 60), (255, 232, 196), (243, 150, 50), (54, 42, 30)),
    3: ((110, 220, 70), (226, 255, 210), (100, 220, 60), (36, 50, 34)),
    4: ((150, 100, 235), (238, 212, 255), (175, 101, 238), (46, 36, 62)),
    'sp': ((150, 235, 150), (228, 252, 222), (80, 210, 85), (34, 42, 44)),
}

# ---- geometry (canvas, the mock's boxes: a texture's opaque bounding box is fitted to each)
BACKING = (141, 457, 386, 494)
STRIPE = (141, 457, 386, 474)
DIVIDERS = (238.5, 281.5)                    # x centres, 5 wide, y 461..489
HEALTH = (148, 462, 234, 487)
GREEN = (205, 463, 233, 486)                 # the green lamp; red / amber at WoR's offsets in the meter art
LAMP_DX = {'red': -34.9185 - 24.1856, 'amber': -5.58585 - 24.1856, 'green': 0.0}   # vocals_health_meter, meter texels
NEEDLE = (226, 474, 235, 488)                # at full health
# 2026-11-10 (user, WoR frames: "the streak meter needle on vocals is way bigger"; mock v1 approved "you did not create
# the bigger needle"): WoR's needle is about twice ours against the lamps: 2x about its bottom centre
NEEDLE_K = 2.0
NEEDLE = ((NEEDLE[0] + NEEDLE[2]) / 2 - (NEEDLE[2] - NEEDLE[0]) * NEEDLE_K / 2, NEEDLE[3] - (NEEDLE[3] - NEEDLE[1]) * NEEDLE_K,
          (NEEDLE[0] + NEEDLE[2]) / 2 + (NEEDLE[2] - NEEDLE[0]) * NEEDLE_K / 2, NEEDLE[3])
NEEDLE_RANGE = 28.0 - (-55.0)                # meter units for health 0..2 (HUD_attach_widget_vocal_sp_combo_meter)
SHEEN = (148, 462, 236, 475)
COMBO = (241, 463, 279, 487)
MULT_BOX = (241, 465, 281, 485)              # the "xN" image (40 x 20 canvas = 128 x 64 texels)
PHRASE = (285, 465, 378, 487)
# 2.05 (user 2026-11-10: "the streak meter (xN) BOX (along with the streak as well) should be slightly scaled down but
# should still be centered"; mock_minor_v1 A approved): the xN box and the phrase box 0.9x about their own centres
# (the grade word keeps the full box, PHRASE_FULL)
BOX_K = 0.9
PHRASE_FULL = PHRASE
PHRASE = ((PHRASE[0] + PHRASE[2]) / 2 - (PHRASE[2] - PHRASE[0]) * BOX_K / 2, (PHRASE[1] + PHRASE[3]) / 2 - (PHRASE[3] - PHRASE[1]) * BOX_K / 2,
          (PHRASE[0] + PHRASE[2]) / 2 + (PHRASE[2] - PHRASE[0]) * BOX_K / 2, (PHRASE[1] + PHRASE[3]) / 2 + (PHRASE[3] - PHRASE[1]) * BOX_K / 2)
NIXIE_DIMS = ((COMBO[2] - COMBO[0]) * BOX_K, (COMBO[3] - COMBO[1]) * BOX_K)   # the xN sprite (plugin kVNixieW / H)
# phrase end (2026-11-03): the DE has no live phrase progress, only the phrase's quality 0..1 when it ends (its script
# ddb4a0e3, plugin swap -> WoR_HUD_vocal_phrase_end). WoR's grade flip (vocal_highway_hud_animate_feedback_spawned):
# the multiplier and the phrase box fold away (scale y -> 0, 0.1 s), the grade word unfolds over both, holds 0.4 s,
# folds, and the meters unfold again; here the phrase box comes back filled to the phrase's quality in WoR's
# vocal_phrase_progress_fill colours (white < 0.6 <= yellow < 0.8 <= green) and keeps it until the next phrase end.
GRADES = [('SLOPPY!', (225, 30, 30)), ('ROUGH', (255, 140, 0)), ('AVERAGE', (255, 255, 255)),
          ('SOLID', (255, 255, 0)), ('EXCELLENT!', (0, 255, 0))]          # WoR vocal_phrase_qualities (vocals.qb)
GRADE_MIN = (0.0, 0.2, 0.4, 0.6, 0.8)
GRADE_TEX = [f'WoR_HUD_vgrade_{i}' for i in range(len(GRADES))]
# WoR footage (WOR_microphone_gameplay, 11-03): the word sits on the phrase box only (canvas 285..378 x 466..486), ~20 tall,
# tight letters, squeezed to the box's width; the multiplier box folds away beside it
WORD_BOX = (PHRASE_FULL[0], 464.0, PHRASE_FULL[2], 488.0)
WORD_H = 20.0                                                            # cap height of the word, canvas units
PP_RGB = ((200, 200, 200), (245, 255, 0), (0, 255, 0))
PP_STEPS = (0.6, 0.8)
FLIP_STEPS = 6                                                           # 0.1 s folds, a step per frame at 60 fps
# (user 2026-11-04: the flip must be smoother; 1.88 waited 1/30 s between 3 steps)
# these ride in the always-loaded UI pak (no 4 MiB cap; the theme pak was at 3.68 MB), like the menu popups' art
UI_TEX = GRADE_TEX + ['WoR_HUD_v_ppfill']
# WoR's "Get Ready!" on the vocal highway (user 2026-11-06: abruptly, 5 s before the first vocal note, for 3 s, centred)
GET_READY_TEXT, GET_READY_TEX = 'Get Ready!', 'WoR_HUD_v_getready'
GET_READY_LEAD, GET_READY_SHOW = 5000, 3000                 # ms
GET_READY_NUDGE = (-22.0, -18.7)                    # user 2026-11-06: centre AND middle of the vocal highway (1.91 frames: 33 px right, 28 px low)
GET_READY_DIMS = (430.0, 46.0)                              # canvas units (WoR footage: ~46 units tall)
# (in the theme pak: a desc names it, tests/run_offline.py integrity_textures_in_theme_pak)
# star power strip (mock v5, user 2026-10-26): 9 tall (was 8) and 1 up, a dark border with a light top lip, the 50 %
# mark 5 wide, drawn over the highway's top line
SP_DY = -2.0                                      # user 2026-11-07: "the star power tube visibly needs to go up a bit"
SP_CAP = (145, 493.0 + SP_DY, 383, 501.0 + SP_DY)  # user 2026-10-27: 1 smaller, 2 down
# 2026-11-04 (user, WoR screenshot vs ours; mock verify/mock_vocal_fix_v1.jpg): no border at all, the fill over the
# tube's gloss at the tube's whole inner height, WoR's shinier colours (SP_PROFILE, rows measured top to bottom on the
# WoR frame), a white tip at the fill's end, the 50 % mark 2 px (1.33 canvas units) thinner
# 2026-11-10 (user: "the vocals star power fill is also misaligned vertically"; band run frames: fill rows 91..101 at
# 1080p, the tube's glass 88..99): the fill 1.5 units up into its tube (the tube itself stays)
SP_FILL_DY = -1.5
SP_FILL_X, SP_FILL_Y = (147.0, 381.0), (493.6 + SP_DY + SP_FILL_DY, 500.4 + SP_DY + SP_FILL_DY)
SP_MARK = (262.67, 493.0 + SP_DY, 266.33, 501.0 + SP_DY)     # the strip's 50 % mark
SP_PROFILE = [(48, 88, 97), (105, 176, 178), (165, 255, 255), (171, 255, 255), (151, 255, 255), (111, 212, 237),
              (60, 148, 211), (17, 76, 108)]
SP_TIP_TEX = 'WoR_HUD_v_sptip'
SP_TIP_LEN = 6.5                             # canvas units along the strip
SP_Z = 4.0                                   # above the vocal highway's lines (its outline sprites: z 2)
# 2026-11-10 (user: the strip "lacks the lightning when charged ... the same as in the other star power tubes except
# it's horizontal"; WoR keeps it through the whole drain): a crackling bolt over each segment's fill, shown while the
# strip is charged (>= 50 %, or star power on and not empty). The plugin finds it by its z, scales it like the fill and
# steps through SP_BOLT_FRAMES textures (UI pak; the desc starts on the blank)
SP_BOLT_FRAMES = 8
SP_BOLT_TEX = [f'WoR_HUD_vsp_bolt{i}' for i in range(SP_BOLT_FRAMES)]
SP_BOLT_Z = 0.1447
SP_BOLT_FPS = 24.0
SP_BOLT_AMP = 1.2                            # 2.05: the bolt's sideways reach, canvas units (was 2.1)
SP_BOLT_GLOW = (1.15, 0.65, (150, 240, 255), 0.9)   # (width, blur, rgb, gain) in canvas units (was 2.6, 1.0, cyan, 1.6)
SP_BOLT_CORE = (0.57, 0.18, (245, 255, 255), 2.0)
# health meter (mock v5): an inner shadow (top + left) and a white gloss over the meter, and a blurred inner shadow in
# each lamp cell
METER_SHADE = 'WoR_HUD_v_meter_shade'
LAMP_SHADE = 'WoR_HUD_v_lamp_shade'
SP_SEGS = 3                                  # the DE's setubes on a vocalist: glow0..2
# the v1 container draws at its layout spot (95, 72) + the container calibration (wor_mp.G_CAL): our descs carry canvas
# coordinates, so their instances sit at minus that
V1_POS = (95.0, 72.0)
# the score group: WoR's vocals spot (the mock: our guitar + vocals group moved by (-56.67, +223.33))
SCORE_POS = (17.058 - 56.67, -363.2697 + 223.33)
VH_NAME = 'vocals_highway_ghwor'
# the root moves down so the silver lines land on WoR's canvas y 494 / 596 (WoR's own root is at y 32; ours draws 3
# units lower than WoR's for the same root, measured: the DE's lines at 464 / 567 with root y 0)
VH_DY = 29.0
# lyric band: WoR's dark band at canvas y 600..632 with the words centred at ~617 (the DE: a 0.4 alpha band 39 tall a
# little lower, words centred ~11 units lower); desc y = canvas y - 430 (the DE's 1-player instance) - VH_DY
# 2026-10-27, overlaid on a WoR frame (canvas): the words were centred ~598 (on the bottom line), WoR's ~617: 19 down,
# the band (centred, just y 0) on WoR's 600..632; the now line 12 right (WoR x 405, ours 393)
# 2.15 (user 2026-12-02, mock A docs/mocks/mock_wor_check_v1_a_lyric_band.png): WoR's band is one near-black strip
# (0.92) across the whole screen with hard edges, rows 169..200 in the 4-player band (WoR Full Band 90 s); the DE's
# three soft pieces (canvas 33..1194, 0.9) are replaced by one plain black sprite across the canvas (full width: the
# Ultrawide Fix stretches it to the screen edges like the lines), 1 unit higher (157 -> 156: rows 169..200)
LYRIC_BAND_Y, LYRIC_BAND_H, LYRIC_BAND_A = 156.0, 32.0, 0.92
LYRIC_BAND_TEX = 'WoR_HUD_lyric_band'
LYRICS_Y = 161.0
NOW_BAR_DX = 12.0
# user 2026-10-30: the orange comet (fireball_bg) and its trail must go, the green now line stays: both at scale 0
# (was WoR's fireball_bg 0.35, the DE's 0.55; singing sparks 0.55 -> 0.2, the DE's 1.6 / 1.5 -> 0.5)
# user 2026-11-04: WoR's orange ball shows only while the player makes noise, no trail. WoR's fireball sprite is
# invisible too (vocal_fireball_color alpha 0); its ball is the singing sparks (the DE's own "base" emitter, which only
# runs while singing; "miss" stays invisible). They come back small, orange-yellow, without velocity (no trail) and
# short-lived, so they stay a ball at the now line
COMET_SCALE = 0.0
COMET_SPARK = (0.5, 0.3)                     # singing sparks' start / end scale (the DE's 1.6 / 1.5 -> 0.5)
# 2026-11-10 (user: "THE FIREBALL IS WAY SMALLER ON WOR"; WoR's core ~11 units, ours ~17): 0.6x
COMET_SPARK = (COMET_SPARK[0] * 0.6, COMET_SPARK[1] * 0.6)
SP_SPARK = COMET_SPARK                       # the star power sparks keep this size (mock_vocal_fixes_v1 D: "as now")
# 2.04 (user 2026-11-10 on run 125649: "align the fireball with the green strikeline and make it smaller, as well as
# adjust its color"; mock_vocal_fixes_v1 C approved): 0.75x again, WoR's yellow (the sung trail's head, 255,255,51 in
# WOR_microphone m033) instead of the orange fade; on the line: the DE anchors pitch_indicator (the comet and its
# particles) at pitch_area's right edge (pos_anchor x 1), 10 units right of our now line at pitch_area's centre
COMET_SPARK = (COMET_SPARK[0] * 0.75, COMET_SPARK[1] * 0.75)
PITCH_INDICATOR_ANCHOR_X = 0.0               # the DE's 1.0
# D ("the star in place of the fireball should be bigger"): the star particle's start scale (the DE's 0.35) x 1.6
STAR_SCALE = 0.35 * 1.6
STAR_LIFE = 0.5                              # 2.05: one star at a time (a new one every STAR_LIFE s, living as long)
# 2.09 (user 2026-11-11: the star "has really few frames when spinning and it looks kinda distorted ... maybe more blue";
# mock_star_v1 approved): the DE gives each new star a random angle and a random spin in -500..500 deg/s, so it jumped
# twice a second: one fixed spin from a fixed angle, STAR_LIFE x STAR_SPIN = 2 x 72 deg (the 5-point star's symmetry),
# so each new star takes over where the last one ended; WoR's bluer colour (m073 brightest 10 % 48,214,254; the DE's
# 64,128,128 -> STAR_RGB, solved over the 2.09 line)
STAR_SPIN = 288.0
STAR_RGB = (60, 202, 218)
# 2.10 (user 2026-11-11: "the fireball star should be spinning"; run band-20261111-023428's video, tools/star_spin.py):
# the DE's particles cannot spin: min / max_rotation give each particle ONE random angle for its life. The star is now a
# sprite of ours in pitch_indicator (the comet's point: it follows the pitch), the plugin turning it STAR_SPIN deg/s and
# fading it in with the star power flag; the particle star is invisible. Its size: the particle's (64 x STAR_SCALE units,
# tips 22.4 px from the centre in the video = mock_star_v1's 22.7)
STAR_SPR_TEX = 'WoR_HUD_vstar_spr'
STAR_SPR_DIMS = 64 * STAR_SCALE
# 2.11 (user 2026-11-11: "the star needs to be blurrier"; mock_star_blur_v1 D approved): WoR's star is soft and
# bright (fit on m073 at our size: ~3.3x our light, a glow around a star that keeps its shape): a soft copy (blur
# STAR_SOFT units, light x1.3) + a wide glow copy (STAR_GLOW units, x2.0), baked into one texture on a 2x canvas
# (the glow reaches past the star's own 64 px frame): the sprite twice as wide, the star itself the same size
STAR_SOFT, STAR_GLOW = (1.5, 1.3), (5.0, 2.0)                   # (blur in units on screen, light x 2.10's)
STAR_SPR_CANVAS = 2
STAR_SPR_DIMS = STAR_SPR_DIMS * STAR_SPR_CANVAS
STAR_SPR_Z = 10.6                            # over fireball_bg (10.5, hidden) in pitch_indicator
# star power (user: "WoR turns the fireball into a spinning blue star"): the DE's scrolling_sp / static_sp tables carry
# WoR's spinning sys_Particle_Star01 (64,128,128, rot +-500 deg/s), but the DE's lil_star texture is empty and the big
# cyan Spark01 (1.5 / 0.5) buries it. The cyan sparks get the singing sparks' treatment (COMET_SPARK, no trail) and
# the star a material of ours on WoR's Star03 (user: "only stroke, no fill", "the last one"; basic_gems 42235207,
# luminance = coverage), 64 px like lil_star (a particle's size follows its texture)
STAR_MAT = 'WoR_HUD_Mat_vstar'
STAR_TEX_PATH = 'tex\\models\\highway\\wor_hud_vstar.dds'
STAR_SRC = os.path.join(paths.WOR_EXTRACT, 'basic_gems_png', '42235207.png')
COMET_SPARK_RGBA = ((255, 240, 90, 255), (255, 215, 20, 0))   # 2.04: yellow (was 255,200,60 -> 255,90,0: orange)
COMET_SPARK_TIME = 0.2
# the now line (mock v3, user 2026-10-26): WoR's green crackling lightning, cyan in star power; ours rides in
# pitch_area (x centre 10) from the top line to the bottom one (now_bar y 30 + pitch_area y 18 = 48 below the root;
# the lines' centres at root y 35 / 137). NOW_FRAMES bolts per colour, the plugin (1.58) steps through them.
# user 2026-11-04: WoR's line is thinner and animates at least 3x faster: the sprite at NOW_W_SCALE of its width (bolt
# and halo together, mock verify/mock_vocal_fix_v1.jpg) and a new bolt every frame (plugin 1.89, 60 a second) out of 8;
# frames 4..7 ride in the UI pak (the theme pak is near its cap; the plugin sets them by name)
NOW_FRAMES = 8
NOW_STROKE_K = 0.32  # 2.09: the strokes' on-screen scale (2.05-2.08's NOW_W_SCALE, the line's tuned thickness)
NOW_W_SCALE = 0.50   # 2.09: the sprite only (room for the zigzag; the strokes stay NOW_STROKE_K). 2.08: 0.32 = 2.05 (user 2026-11-10: "slightly thinner"; mock_minor_v1 D): 0.40 x 0.8. user 2026-11-06 (later): 0.22 too thin, 'turn it up to 28'; 2026-11-07: "slightly thicker", then 40
#                          # user 2026-11-06: thinner again (0.55 -> 0.35 -> 0.22; WoR's is a hairline)
NOW_TEX = [f'WoR_HUD_vnow_g{i}' for i in range(NOW_FRAMES)]
NOW_SP_TEX = [f'WoR_HUD_vnow_c{i}' for i in range(NOW_FRAMES)]
UI_TEX += NOW_TEX[1:] + NOW_SP_TEX                 # 2.09: 128 wide; only the desc's NOW_TEX[0] in the theme pak
UI_TEX += SP_BOLT_TEX                                       # set by the plugin by name
# 2.08 (user 2026-11-10: "a full color calibration on vocals ... the correct star power strike line color and opacity";
# mock_vocal_cal_v1 B): (40,160,10) (165,225,70) / (0,200,215) (110,235,245) + an SP halo; in game still too bright.
# 2.09 (mock_line_cal_v1 approved, user: "proceed with everything, INCLUDING the 2 suggestions"): calibrated on CLEAN
# measures (rows with nothing crossing the line; WoR frames on a plain background, excess over it) through a render
# model checked against the 2.07 + 2.08 runs (tools/mock_line_cal_v2.py): WoR's green line is a modest core in a ~20-unit
# green glow (a halo sprite out of star power, NOW_G_HALO_*), its SP line a core barely over a wide cyan halo (refitted
# to WoR m073, the one clean SP frame); the bolt zigzags as WoR's (per-row offset of the brightest pixel: green 0.56,
# SP 0.86 units; 2.08 0.26): NOW_ZIG x 2.08's amplitude
NOW_ZIG = {'g': 2.55, 'sp': 3.57}
NOW_GLOW, NOW_CORE = (10, 38, 7), (40, 54, 45)
NOW_SP_GLOW, NOW_SP_CORE = (0, 64, 45), (30, 74, 52)
# 2.11 (mock_sp_glow_v1 approved): with WoR_sp_bg under it (2.10) the SP glow was 1.3-1.5x WoR m073's from 2 units out
# (the model vs that run 0.9): the halo refitted to m073's residual over the bolt, the bolt's core x1.5 (G, B) and its
# own glow x1.1 so its per-row peak stays WoR's (34,197,172 vs 34,196,174); vs m073 16.1 -> 1.6
NOW_SP_GLOW, NOW_SP_CORE = (0, 70, 50), (30, 111, 78)
NOW_HALO_TEX, NOW_HALO_RGB, NOW_HALO_W = 'WoR_HUD_vnow_halo', (30, 205, 205), 64.0
NOW_HALO_PROF = ((0, 0.62), (2, 0.60), (4, 0.50), (6, 0.44), (8, 0.38), (10, 0.30), (12, 0.21), (16, 0.125), (20, 0.06),
                 (24, 0.024), (28, 0.01), (32, 0.0))
NOW_HALO_RGB = (29, 197, 205)                                                  # 2.11 (mock_sp_glow_v1)
NOW_HALO_PROF = ((0, .545), (2, .45), (4, .359), (6, .316), (8, .264), (10, .207), (12, .172), (14, .141), (16, .102),
                 (20, .054), (24, .03), (28, .012), (32, 0.0))
NOW_G_HALO_TEX, NOW_G_HALO_RGB, NOW_G_HALO_W = 'WoR_HUD_vnow_ghalo', (30, 255, 5), 48.0
NOW_G_HALO_PROF = ((0, 0.40), (1, 0.40), (2, 0.35), (3, 0.30), (4, 0.265), (6, 0.20), (8, 0.153), (10, 0.114), (12, 0.082),
                   (16, 0.043), (20, 0.012), (24, 0.0))
# the highway in star power: WoR's turns dark blue (0,0,41 on its plain frames): a blue layer over the background (bG),
# faded in with the flag (the texture holds the colour and opacity: over black it gives SP_BG_RGB x SP_BG_A)
SP_BG_TEX, SP_BG_RGB, SP_BG_A = 'WoR_HUD_vsp_bg', (0, 0, 63), 0.65
NOW_BOX = (10.0, 35.0 - 48.0, 28.0, 137.0 - 35.0)   # (x centre, top, width, height) in pitch_area
# white arrowheads on both lines at the now line (mock v4: 10 x 13, on the lines, over the lightning)
SPIKE_TEX = {'down': 'WoR_HUD_vspike_down', 'up': 'WoR_HUD_vspike_up'}
SPIKE_PAD = (4, 6)                           # texels of shadow room: each side, the tip (2026-11-06)
SPIKE_SHADOW_OFF, SPIKE_SHADOW_BLUR, SPIKE_SHADOW_A = (1, 2), 2.2, 0.62
SPIKE_W, SPIKE_H = 13.0 * (40 + 2 * SPIKE_PAD[0]) / 40, 17.0 * (52 + SPIKE_PAD[1]) / 52   # the arrow stays 13 x 17
# star power (mock v3): a cyan glow band on the top line and along the lyric band's bottom edge, in the root (the top
# line spans root x -221..880; the lyric band's bottom edge is at root y 157)
SP_GLOW_TEX = 'WoR_HUD_vsp_glow'
SP_GLOW_X = (-221.0, 880.0)
SP_GLOW_Y = (35.0, 173.0)
# 2026-11-10 (user, WoR frames: "the highway star power glow only occurs in a gradient like way in the middle (with both
# ends fading)", "the gradient glow is solely on top"; mock_vocal_wor_v1 approved): WoR's Create_Vocals_Star_Power_Effect,
# sidebar01_glow01 (basic_gems 9ecd4133, a vertical bar fading at both ends) turned 90 deg, 1152 x 64 units, centred 200
# units right of WoR's highway centre (canvas x 753 + 200), in Default_SP_FX_Color's cyan; the top line only
SP_GLOW_SRC = os.path.join(paths.WOR_EXTRACT, 'basic_gems_png', '9ecd4133.png')
# 2.04 (user 2026-11-10 on run 125649: "fix the gradient on top of vocals (it seems not aligned, so it cuts abruptly in
# the end to the right)"; mock_vocal_fixes_v1 A approved): 2.00's glow was turned the wrong way (dim at the now line,
# brightest at its right end, sliced there by the 16:9 clip while the lines run on to the ultrawide edge). WoR
# (m044 / m046 / m114) is brightest right after the now line and fades to the right. Now the texture is turned the
# other way and laid over the whole 16:9 canvas (1280 wide, like the lines: the ultrawide add-on stretches full-width
# sprites to the screen), its bright end at SP_GLOW_U0 of the width (under the vocal panel), fading to 0 at the right
SP_GLOW_DIMS = (1280.0, 64.0)
SP_GLOW_CX = 640.0                           # canvas x
SP_GLOW_U0 = 0.30
SP_GLOW_TEX_W = 512
SP_GLOW_LINE_Y = 34.0                        # root y of the top line's bright row
SP_GLOW_RGB, SP_GLOW_GAIN = (0, 255, 255), 0.85
# the highway's background (the DE: white 0.3 tinted teal by its bg_rgba prop): WoR's dim dark
# (2026-11-10, user: "double check the opacity"; WoR frames ~0.65 black; mock approved "yes 0.65")
HIGHWAY_BG_RGBA, HIGHWAY_BG_ALPHA = (0, 0, 0, 255), 0.65
# notes (mock v5): WoR's thin yellow outline, rectangular, with a warm blur. The DE draws a note as one sprite with
# the theme's sung-note texture (field c5e00a8d, a 32-row profile: tube rows 7..24) stretched along it, so the end
# edges are in the texture: one texture per length band (the plugin picks the band from the sprite's width on screen),
# each with ends ~3 canvas units wide. The connector between notes (field f6faf84b) is blank like WoR.
NOTE_W = 1024                                               # 2.07: 4x longer (was 256: < 1 texel a unit on long notes)
NOTE_BANDS = [12.0 * 2 ** (i / 2) for i in range(12)]      # lower edges of the length bands, canvas units
NOTE_TEX = [f'WoR_HUD_vnote_{i}' for i in range(len(NOTE_BANDS))]
# 2.08 (mock_vocal_cal_v1 B): WoR's sung fill 255,255,54 (video median; 2.07 255,244,60), unsung outline 255,233,57.
# 2.07: (255, 244, 60), (255, 255, 190), (255, 215, 70)
NOTE_RGB, NOTE_CORE, NOTE_GLOW = (255, 255, 54), (255, 255, 175), (255, 212, 35)
NOTE_EDGE = 3.0                                             # outline thickness, canvas units (until 2.04)
# 2.05 (user 2026-11-10 on WoR crops: notes "slightly more spaced", "slightly thinner, with the left and right borders
# being thinner than top and bottom, those borders are slightly blurrier too"; mock_minor_v1 F approved; WoR's wall
# centres 9.6..11.4 units apart, ours 14.9): 0.8x as tall, walls 2.6 (top / bottom) and 1.8 (ends), the ends 1.5 in
# 2.06 (user 2026-11-10 after run band-20261110-204937: "you did not fix the size of the vocal notes"; measured in units
# vs WoR's video: walls 11.3 apart (WoR 9-10), the inside 0.37 of the wall's brightness (WoR ~0: the 2.05 glow filled
# it), back-to-back gap 3 (WoR ~7); mock_notes_v2 approved): 0.76x, walls 2.4 / 1.5, ends 5 units in (at most 15 % of
# the band's middle length, short notes keep a body), a small glow (NOTE_GLOW_GROW wider than the walls, NOTE_GLOW_GAIN)
# 2.07 (user on 2.06 in game: the "LEFT AND RIGHT BORDERS ... STILL NOT THINNER" and the hit fill smaller, not asked
# for; mock_notes_v3 approved): the end walls 0.9 units, blurred 0.45 along the note (0.3 across), the glow 0.2 units
# past the ends (0.6 past the top / bottom), NOTE_W 1024; the hit fill's reach is 2.05's again (note_fill_span,
# FILL_OVERLAP_Y), not the outline's inside. Measured on renders: ends 1.5-1.8 units FWHM, top / bottom 3.5.
NOTE_H_K, NOTE_EDGE_Y, NOTE_EDGE_X, NOTE_END_INSET = 0.76, 2.4, 0.9, 5.0
NOTE_END_INSET_MAX = 0.15                                   # of the band's middle length
NOTE_GLOW_BLUR, NOTE_WALL_BLUR = (0.9, 1.2), (0.45, 0.3)    # canvas units (along, across the note)
NOTE_GLOW_GROW, NOTE_GLOW_GAIN = (0.2, 0.6), 1.0            # the glow outline's extra width (x, y units), its alpha gain
NOTE_H_CANVAS = 15.0                                        # vocal_sung_note_height
# lyrics (mock v3): WoR's scale 0.4 (the DE: 0.55 x 0.75); sung words WoR blue, the current one WoR yellow
LYRIC_SCALE = (0.4, 0.4)
LYRIC_RGBA = {'upcoming': (236, 236, 236, 255), 'current': (254, 233, 53, 255), 'sung': (120, 112, 245, 255)}
# 2.16a (polish 4.12 / 4.13, approved as mocked): the lyric colours as WoR's: upcoming warm cream, sung a deeper blue
# (the mock's factors on our render). Set HERE, not in the 2.16 block below: SCRIPTS (_globals_body) is built at import,
# so 2.16's later redefinition never reached the game (run band-20261202-110407 drew 236,236,236 and 2.15's blue)
LYRIC_RGBA_215 = LYRIC_RGBA
LYRIC_RGBA = dict(LYRIC_RGBA, upcoming=(243, 239, 224, 255), sung=(95, 81, 220, 255))
LYRIC_RGBA_DE = {'upcoming': (200, 200, 200, 255), 'current': (240, 60, 240, 255), 'sung': (64, 64, 64, 255)}
LYRIC_SCALE_DE = (0.55, 0.75)
LYRIC_FONT = 'WoR_HUD_lyric_a1'
FONT_SRC = {LYRIC_FONT: paths.wor('ui_shared', 'fontgrid_lyric_a1.fnt.xen')}

HEALTH_NAME, MULT_NAME, SP_NAME = 'wor_vocal_health_ghwor', 'wor_vocal_mult_ghwor', 'wor_vocal_sp_ghwor'


def _png(name):
    d, n = ART[name]
    return Image.open(os.path.join(d, n + '.png')).convert('RGBA')


def _fit(lid, tex, box, z, **kw):
    """A sprite whose texture's opaque bounding box lands on canvas box (x0, y0, x1, y1)."""
    im = _png(tex) if tex in ART else None
    w, h = im.size
    bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox() or (0, 0, w, h)
    sx, sy = (box[2] - box[0]) / (bb[2] - bb[0]), (box[3] - box[1]) / (bb[3] - bb[1])
    return E(lid, 'SpriteElement', pos=(box[0] - bb[0] * sx, box[1] - bb[1] * sy), dims=(w * sx, h * sy), just=(-1, -1),
             z=z, texture=tex, **kw)


def _texel_scale(tex, box):
    im = _png(tex)
    bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    return (box[2] - box[0]) / (bb[2] - bb[0])


def _sink(lid, kind='SpriteElement'):
    return E(lid, kind, dims=(4, 4), alpha=0.0, texture='WoR_HUD_blank')


def _centre(box):
    return ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)


def health_desc():
    s = _texel_scale('WoR_HUD_v_health', HEALTH)
    gy, gh = _centre(GREEN)[1], GREEN[3] - GREEN[1]
    lamps = []
    for c, a in (('red', 0.0), ('amber', 1.0), ('green', 0.0)):           # a song starts at health 1 (amber)
        lamps.append(_fit(f'lamp_{c}', f'WoR_HUD_v_{c}', _lamp_box(c), 0.147, alpha=a))   # 2.16: red widened (4.15)
    # needle: health 2 at NEEDLE, health 0 NEEDLE_RANGE meter units left; the DE moves needle_src from (0,-105) to
    # (0,-5) in an anchor turned -90 deg (child (0, y) -> screen (y, 0)) and scaled k
    k = NEEDLE_RANGE * s / 100.0
    nx2, ny = _centre(NEEDLE)
    anchor_x = (nx2 - NEEDLE_RANGE * s) + 105.0 * k
    nd = _fit('needle', 'WoR_HUD_v_needle', NEEDLE, 0.5)
    nd.pos, nd.just, nd.rot = (0.0, 0.0), (0, 0), 90.0
    nd.dims = (nd.dims[0] / k, nd.dims[1] / k)
    src = E('needle_src', 'ContainerElement', pos=(0.0, -5.0), dims=(4, 4), just=(0, 0), z=0.5, children=[nd])
    anchor = E('needle_anchor', 'ContainerElement', pos=(anchor_x, ny), dims=(4, 4), just=(0, 0), scale=(k, k),
               rot=-90.0, z=0.5, children=[src])
    # inner shadows: one over the meter (top + left edge, and the gloss), one per lamp cell
    # 2026-11-10 (user, mock v1: "remove the gloss solely from the current rock meter status"): the lamps draw over the
    # meter's gloss (the sheen and meter_shade's white) with plain blending, so the lit lamp is flat and the dark ones
    # keep the gloss; each lamp cell's inner shadow stays over its lamp
    # 2.16 (polish 4.15): the meter's left edge MB_DX further left, the red lamp's cell widened with it
    shades = [E('meter_shade', 'SpriteElement', pos=(HEALTH[0] + MB_DX, HEALTH[1]),
                dims=(HEALTH[2] - HEALTH[0] - MB_DX, HEALTH[3] - HEALTH[1]), just=(-1, -1), z=0.145, texture=METER_SHADE)]
    for c in ('red', 'amber', 'green'):
        bx = _lamp_box(c)
        shades.append(E(f'lamp_shade_{c}', 'SpriteElement', pos=((bx[0] + bx[2]) / 2, gy), dims=(bx[2] - bx[0], gh),
                        just=(0, 0), z=0.148, texture=LAMP_SHADE))
    kids = [_fit('meter', 'WoR_HUD_v_health', HEALTH, 0.13), *lamps, *shades, anchor,
            _fit('sheen', 'WoR_HUD_v_sheen', SHEEN, 0.142, alpha=0.7),
            _sink('red_rgba_sink'), _sink('red_glow_sink')]
    root = E('vocal_health', 'ContainerElement', dims=(1280, 720), just=(-1, -1), children=kids)
    props = [('side_meter_needle_pos', 'needle_src', 'Pos'), ('side_meter_needle_scale', 'needle_src', 'Scale'),
             ('TOP_meter_red_ON_alpha', 'lamp_red', 'alpha'), ('TOP_meter_yellow_ON_alpha', 'lamp_amber', 'alpha'),
             ('TOP_meter_green_ON_alpha', 'lamp_green', 'alpha'),
             ('TOP_meter_red_ON_rgba', 'red_rgba_sink', 'rgba'), ('top_red_glow_rgba', 'red_glow_sink', 'rgba')]
    return desc(HEALTH_NAME, root, props)


def _centred(e):
    """The same sprite with just (0, 0) at its rectangle's centre, so a y scale folds it about its middle."""
    e.pos = (e.pos[0] + e.dims[0] / 2, e.pos[1] + e.dims[1] / 2)
    e.just = (0, 0)
    return e


# inside the tube's glass; 2026-11-07 (user: "the fill of the precision bar needs to go right by some pixels, it's not
# aligned with its bar"): the visible glass is canvas ~289..374 (1v frames, 5x zoom), the fill started at 286 and would
# run past the glass's right end when full
PP_FILL_BOX = (PHRASE[0] + 3.5 * BOX_K, PHRASE[1] + 1.0 * BOX_K, PHRASE[2] - 3.0 * BOX_K, PHRASE[3] - 1.0 * BOX_K)
# 1.89 (user 2026-11-04: the box must register while singing): the plugin drives the fill every frame from the DE's
# vocal player object (hits / ticks so far x the phrase's elapsed part), WoR's white / yellow / green (PP_RGB at
# PP_STEPS) by its level, empty again after each grade flip as in WoR; it finds the fill by this z (unique)
PP_FILL_Z = 0.1357


def mult_desc():
    cx, cy = _centre(COMBO)
    fill = _fit('phrase_fill', 'WoR_HUD_v_ppfill', PP_FILL_BOX, PP_FILL_Z, blend='Add')
    # scale x = the live level from the fill's left end (plugin), scale y folds it about the middle (the grade flip)
    fill.pos, fill.just = (fill.pos[0], fill.pos[1] + fill.dims[1] / 2), (-1, 0)
    fill.scale = (0.0, 1.0)
    # the desc starts on the theme pak's blank: the plugin sets the real texture (UI pak) by name
    fill.extra['texture'] = 'WoR_HUD_blank'
    wx, wy = _centre(WORD_BOX)
    kids = [_fit('backing', 'WoR_HUD_v_backing', BACKING, 0.10),
            _fit('stripe', 'WoR_HUD_v_stripe', STRIPE, 0.12, rgba=FRAME_BLUE + (255,)),
            *[_fit(f'div{i}', 'WoR_HUD_v_div', (x - 2.5, 461, x + 2.5, 489), 0.11) for i, x in enumerate(DIVIDERS)],
            # the box is baked into the "xN" images (MULT_STYLE): the combo art only under them
            _fit('combo', 'WoR_HUD_v_combo', COMBO, 0.13, alpha=0.0),
            E('nixie', 'SpriteElement', pos=(cx, cy), dims=NIXIE_DIMS,
              just=(0, 0), z=0.2, texture=MULT_TEX[1]),
            _centred(_fit('phrase_tube', 'WoR_HUD_v_tube', PHRASE, 0.13)),
            fill,
            E('grade_word', 'SpriteElement', pos=(wx, wy), dims=(WORD_BOX[2] - WORD_BOX[0], WORD_BOX[3] - WORD_BOX[1]),
              just=(0, 0), z=0.3, alpha=0.0, scale=(1.0, 0.0), texture='WoR_HUD_blank'),
            _sink('nixie_rgba_sink'), _sink('mult_bg_sink')]
    sinks = [_sink(f'light{i}_sink') for i in range(5)]
    kids += sinks + [_sink('streak_text_sink', 'SpriteElement')]
    root = E('vocal_mult', 'ContainerElement', dims=(1280, 720), just=(-1, -1), children=kids)
    props = [('nixie_texture', 'nixie', 'texture'), ('nixie_rgba', 'nixie_rgba_sink', 'rgba'),
             ('mult_bg_alpha', 'mult_bg_sink', 'alpha')]
    props += [(f'light{i}_texture', f'light{i}_sink', 'texture') for i in range(5)]
    # ours, set by WoR_HUD_vocal_grade at each phrase end
    props += [('WoR_nixie_scale', 'nixie', 'Scale'), ('WoR_pp_tube_scale', 'phrase_tube', 'Scale'),
              ('WoR_pp_fill_scale', 'phrase_fill', 'Scale'),
              ('WoR_word_texture', 'grade_word', 'texture'),
              ('WoR_word_scale', 'grade_word', 'Scale'), ('WoR_word_alpha', 'grade_word', 'alpha')]
    return desc(MULT_NAME, root, props)


def sp_desc():
    x0, x1 = SP_FILL_X
    y0, y1 = SP_FILL_Y
    seg = (x1 - x0) / SP_SEGS
    kids = [_fit('cap', 'WoR_HUD_v_cap', SP_CAP, 0.12),
            E('mark', 'SpriteElement', pos=SP_MARK[:2], dims=(SP_MARK[2] - SP_MARK[0], SP_MARK[3] - SP_MARK[1]),
              just=(-1, -1), z=0.16, rgba=(20, 20, 24, 255), texture='WoR_HUD_v_cap')]
    for i in range(SP_SEGS):
        # child (x, y) -> screen (y, -x): the sprite's height runs right along the strip, its width across it. The
        # fill is opaque over the tube (its gloss under the fill, user 2026-11-04)
        fill = E(f'glow{i}', 'SpriteElement', pos=(0.0, 0.0), dims=(y1 - y0, seg), just=(0, -1), scale=(1.0, 0.0),
                 z=0.14, texture=SP_FILL)
        # the white tip at the fill's end: the plugin moves it with the fill and shows it while the segment fills
        tip = E(f'tip{i}', 'SpriteElement', pos=(0.0, 0.0), dims=(y1 - y0 + 2.0, SP_TIP_LEN), just=(0, 0), alpha=0.0,
                z=0.145, texture=SP_TIP_TEX, blend='Add')
        # 2026-10-30 (1v run: the strip never moved): the DE's setubes widget scales the element behind each TEXTURE
        # prop, which was a sink, so the fill never moved. Both props now go to glow{i}_src, the fill's invisible
        # sibling (the DE's texture writes resize it, not the strip); the plugin copies its fill (scale y / x) onto
        # glow{i} every frame, like a multiplayer tube's level source
        src = E(f'glow{i}_src', 'SpriteElement', dims=(4, 4), just=(0, -1), alpha=0.0, z=0.13, texture='WoR_HUD_blank')
        # the charged lightning over the fill (SP_BOLT_*): laid out like the fill, scaled with it by the plugin
        bolt = E(f'bolt{i}', 'SpriteElement', pos=(0.0, 0.0), dims=(y1 - y0, seg), just=(0, -1), scale=(1.0, 0.0),
                 alpha=0.0, z=SP_BOLT_Z, texture='WoR_HUD_blank', blend='Add')
        kids.append(E(f'seg{i}', 'ContainerElement', pos=(x0 + i * seg, (y0 + y1) / 2), dims=(4, 4), just=(0, 0),
                      rot=-90.0, z=0.14, children=[fill, src, tip, bolt]))
    root = E('vocal_sp', 'ContainerElement', dims=(1280, 720), just=(-1, -1), children=kids)
    props = []
    for i in range(SP_SEGS):
        props += [(f'glow{i}_scale', f'glow{i}_src', 'Scale'), (f'glow{i}_texture', f'glow{i}_src', 'texture')]
    return desc(SP_NAME, root, props)


def descs():
    return [health_desc(), mult_desc(), sp_desc()]


def _font(name):
    """A WoR font converted to the PC format (cached under build/fonts_cache)."""
    import wor_font
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'fonts_cache', name + '.fnt.xen')
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        wor_font.convert(paths.wor('ui_shared', name + '.fnt.xen'), out)
    return out


def _glyphs(font, s, h, rgb, kx=1.0):
    import mock_fail_popup as fonts
    t = fonts.text(font, s, 160, rgb)
    t = t.crop(t.getbbox())
    return t.resize((max(1, round(t.width * h / t.height * kx)), h), Image.LANCZOS)


def _mult_image(n, style):
    """The "xN" image with its box (MULT_STYLE), drawn at 6 texels per canvas unit over the COMBO box (38 x 24)."""
    from PIL import ImageDraw, ImageFilter
    xc, fill, glow, tint = MULT_STYLE[style]
    S = 6
    W, H = round((COMBO[2] - COMBO[0]) * S), round((COMBO[3] - COMBO[1]) * S)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, W - 1, H - 1), 4 * S, fill=tint + (255,))
    d.rounded_rectangle((S, S, W - 1 - S, H // 2), 3 * S, fill=tuple(min(255, c + 14) for c in tint) + (255,))
    text, num_b = _font('fontgrid_text_a1'), _font('fontgrid_numeral_A1_b')
    x = _glyphs(text, 'x', 12 * S, xc)
    dg = _glyphs(text, str(n), 20 * S, fill, kx=1.2)
    over = _glyphs(num_b, str(n), 20 * S, (255, 255, 255), kx=1.2).resize(dg.size, Image.LANCZOS)
    over.putalpha(over.getchannel('A').point(lambda v: int(v * 0.3)))
    dg.alpha_composite(over)
    dx, dy = W - dg.width - 3 * S, (H - dg.height) // 2
    a = Image.new('L', (W, H), 0)
    a.paste(dg.getchannel('A'), (dx, dy))
    a = a.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(6.6))
    out.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), c) for c in glow] + [a.point(lambda v: min(255, v * 2))]))
    out.alpha_composite(dg, (dx, dy))
    out.alpha_composite(x, (2 * S, H - x.height - 3 * S))
    # 2026-11-10 (user, mock v1: "add more gloss specifically to the xN box"): a white gloss over the box's top half,
    # strongest at the top edge, inside the box's rounded outline
    g = Image.new('L', (W, H), 0)
    dr = ImageDraw.Draw(g)
    gh = round(0.5 * H)
    for y in range(gh):
        dr.line((0, S + y, W, S + y), fill=int(MULT_GLOSS * (1 - y / gh) ** 1.4))
    shape = Image.new('L', (W, H), 0)
    ImageDraw.Draw(shape).rounded_rectangle((S, S, W - 1 - S, H - 1 - S), 3 * S, fill=255)
    from PIL import ImageChops
    out.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 255)] * 3 + [ImageChops.multiply(g, shape)]))
    return out.resize((256, 128), Image.LANCZOS)


def _spaced(font, s, h, rgb, gap=0.10):
    """A word drawn glyph by glyph (the strip renderer runs the letters together), gap x h between glyphs, h tall."""
    import mock_fail_popup as fonts
    parts = []
    for ch in s:
        if ch == ' ':   # (2026-11-06, "Get Ready!") the font has no space glyph: a gap of 0.35 x h
            parts.append(Image.new('RGBA', (round(0.35 * 160), 1), (0, 0, 0, 0)))
            continue
        t = fonts.text(font, ch, 160, rgb)
        bb = t.getbbox()
        parts.append(t.crop((bb[0], 0, bb[2], t.height)))
    g = round(gap * 160)
    out = Image.new('RGBA', (sum(p.width for p in parts) + g * (len(parts) - 1), max(p.height for p in parts)), (0, 0, 0, 0))
    x = 0
    for p in parts:
        out.alpha_composite(p, (x, 0))
        x += p.width + g
    out = out.crop(out.getbbox())
    return out.resize((max(1, round(out.width * h / out.height)), h), Image.LANCZOS)


def _grade_image(i):
    """The grade word (WoR's vocals_word_compliment: fontgrid_text_a1 in the grade's colour, grey_dk shadow 1 unit down
    right), centred in WORD_BOX at 6 texels per canvas unit."""
    from PIL import ImageFilter
    word, rgb = GRADES[i]
    S = 6
    W, H = round((WORD_BOX[2] - WORD_BOX[0]) * S), round((WORD_BOX[3] - WORD_BOX[1]) * S)
    t = _spaced(_font('fontgrid_text_a1'), word, round(WORD_H * S), rgb)
    if t.width > W - 2 * S:                                  # squeezed to the box's width like WoR's (height kept)
        t = t.resize((W - 2 * S, t.height), Image.LANCZOS)
    x, y = (W - t.width) // 2, (H - t.height) // 2
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('L', (W, H), 0)
    sh.paste(t.getchannel('A'), (x + S, y + S))
    sh = sh.filter(ImageFilter.GaussianBlur(S * 0.4))
    out.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 40)] * 3 + [sh]))
    out.alpha_composite(t, (x, y))
    return out.resize((256, 64), Image.LANCZOS)          # ~205 x 36 px at 1080p


def _get_ready_image():
    """WoR's "Get Ready!" on the vocal highway: fontgrid_title_a1 in white with the grade words' dark soft shadow,
    filling GET_READY_DIMS (512 x 64 texture)."""
    from PIL import ImageFilter
    S = 4
    W, H = round(GET_READY_DIMS[0] * S / 3), round(GET_READY_DIMS[1] * S / 3)
    t = _spaced(_font('fontgrid_title_a1'), GET_READY_TEXT, round(H * 0.78), (255, 255, 255))   # WoR's brush title font
    if t.width > W - 2 * S:
        t = t.resize((W - 2 * S, t.height), Image.LANCZOS)
    x, y = (W - t.width) // 2, (H - t.height) // 2
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('L', (W, H), 0)
    sh.paste(t.getchannel('A'), (x + S // 2, y + S // 2))
    sh = sh.filter(ImageFilter.GaussianBlur(S * 0.5))
    out.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 30)] * 3 + [sh]))
    out.alpha_composite(t, (x, y))
    return out.resize((512, 64), Image.LANCZOS)


def pp_rgb(q):
    """WoR's phrase progress fill colour for a quality 0..1."""
    return PP_RGB[sum(q >= s for s in PP_STEPS)]


def _lightning(core, halo, seed, zig=1.0):
    """One frame of the now line: a jagged bolt with a soft halo, 128 x 256 texels over the sprite (NOW_BOX[2] x
    NOW_W_SCALE wide on screen, NOW_BOX[3] tall). 2.09: drawn in on-screen units (strokes NOW_STROKE_K of their 2.08
    texture units, as 2.05-2.08 showed them), the zigzag zig x 2.08's, at 4x then downsampled"""
    import random
    from PIL import ImageDraw, ImageFilter
    S = 4
    W, H = 128 * S, 256 * S
    kx = W / (NOW_BOX[2] * NOW_W_SCALE)                    # texels a unit on screen
    rnd = random.Random(seed)
    pts, y = [], 0.0
    while y < H:
        pts.append((W / 2 + rnd.uniform(-2.2, 2.2) * NOW_STROKE_K * zig * kx, y))
        y += rnd.uniform(3, 7) * H / NOW_BOX[3]
    pts.append((W / 2, H))

    def layer(width, blur, rgb, k):
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).line(pts, fill=255, width=max(1, round(width * NOW_STROKE_K * kx)))
        m = m.filter(ImageFilter.GaussianBlur(blur * NOW_STROKE_K * kx)).point(lambda v: min(255, int(v * k)))
        return Image.merge('RGBA', [Image.new('L', (W, H), c) for c in rgb] + [m])
    out = layer(6, 3.5, halo, 1.4)                         # the halo fades out inside the texture
    out.alpha_composite(layer(3, 1.2, halo, 2.0))
    out.alpha_composite(layer(1, 0.4, core, 2.5))
    return out.resize((W // S, H // S), Image.LANCZOS)


def _sp_bolt(seed):
    """One frame of the star power strip's charged lightning (mock_vocal_wor_v1 row C): a jagged bolt along the strip,
    white core in a cyan glow, 32 texels across the strip x 256 along it (a segment: ~6.8 x 78 units; the texture's
    rows run along the strip in the turned segment).
    2.05 (user 2026-11-10: "the fill on the bottom must not move, solely the electric lightning"; mock_minor_v1 B
    approved): the old bolt's wide halo (2.6 units, added over the fill) made the fill itself wobble; now a thin
    bolt (SP_BOLT_AMP) with a narrow glow, the fill under it static."""
    import random
    from PIL import ImageDraw, ImageFilter
    W, H = 32, 256
    across, along = SP_FILL_Y[1] - SP_FILL_Y[0], (SP_FILL_X[1] - SP_FILL_X[0]) / SP_SEGS
    kx, ky = W / across, H / along
    rnd = random.Random(seed)
    pts, y = [], 0.0
    while y < H:
        pts.append((W / 2 + rnd.uniform(-SP_BOLT_AMP, SP_BOLT_AMP) * kx, y))
        y += rnd.uniform(2.0, 4.7) * ky
    pts.append((W / 2 + rnd.uniform(-SP_BOLT_AMP, SP_BOLT_AMP) * kx, H))

    def layer(width, blur, rgb, k):
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).line(pts, fill=255, width=max(1, round(width * kx)))
        m = m.filter(ImageFilter.GaussianBlur(blur * kx)).point(lambda v: min(255, int(v * k)))
        return Image.merge('RGBA', [Image.new('L', (W, H), c) for c in rgb] + [m])
    out = layer(*SP_BOLT_GLOW)
    out.alpha_composite(layer(*SP_BOLT_CORE))
    return out


def _spike_211(direction):
    """(2.11's arrowhead; 2.12 draws it at WoR's size over its rim: _spike) WoR's white arrowhead (vocal_health_meter_needle's shape), 40 x 52 texels, pointing down or up, over a soft dark
    drop shadow (user 2026-11-06: "the spikes need slightly more shadow"). The texture is padded SPIKE_PAD texels on
    the sides and at the tip for the shadow (SPIKE_W / SPIKE_H grow by the same share, so the arrow keeps its size)."""
    from PIL import ImageChops, ImageDraw, ImageFilter
    w, h = 40, 52
    px, pt = SPIKE_PAD
    W, H = w + 2 * px, h + pt
    sh = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sh).polygon(((px - 1, 0), (px + w + 1, 0), (px + w / 2, h + 3)), fill=255)
    sh = ImageChops.offset(sh, *SPIKE_SHADOW_OFF).filter(ImageFilter.GaussianBlur(SPIKE_SHADOW_BLUR))
    im = Image.merge('RGBA', [Image.new('L', (W, H), 0)] * 3 + [sh.point(lambda v: int(v * SPIKE_SHADOW_A))])
    arrow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(arrow)
    d.polygon(((px, 0), (px + w, 0), (px + w / 2, h)), fill=(150, 150, 155, 255))
    d.polygon(((px + 8, 0), (px + w - 8, 0), (px + w / 2, h - 12)), fill=(255, 255, 255, 255))
    im.alpha_composite(arrow)
    return im if direction == 'down' else im.transpose(Image.FLIP_TOP_BOTTOM)


def _spike_geom():
    """2.12: our arrowhead (_spike_211, 48 x 58 texels) at WoR's size: (kx, ky units a texel, the arrow's box in
    texels (x0, x1, y0, y1)), as mock_vocal_wor_v3.draw_arrows"""
    import numpy as np
    im = np.asarray(_spike_211('down')).astype(float) / 255
    m = (im[..., 3] > 0.5) & (im[..., :3].mean(2) > 0.4)
    ys, xs = np.where(m)
    box = (xs.min(), xs.max() + 1, ys.min(), ys.max() + 1)
    k = v3_cal()['arrow_k']
    return SPIKE_ARROW[0] * k[0] / (box[1] - box[0]), SPIKE_ARROW[1] * k[1] / (box[3] - box[2]), box, im


def _spike_dims_212b():
    """2.12: the arrowhead sprite (units): SPIKE_SW wide, the rim room + the arrow's texture tall"""
    kx, ky, box, im = _spike_geom()
    return SPIKE_SW, SPIKE_ROOM - box[2] * ky + im.shape[0] * ky


def spike_dims():
    """2.12c: WoR's needle sprite at WoR's desc size (32 x 32 texels at Scale 0.75 x 0.5 = 24 x 16 units) x SPIKE_NEEDLE s"""
    return 24.0 * SPIKE_NEEDLE['s'], 16.0 * SPIKE_NEEDLE['s']


def _spike(direction):
    """2.12c (user 2026-11-30: "0.95 still but make the shadow darker", mock_arrows_needle_v2 'shadow x3'): WoR's own
    arrowhead texture vocal_health_meter_needle (grey-white body, black stroke, black band under the base, soft shadow),
    pointing up as stored, 'down' = rotated 180 (WoR's desc: rot_angle 180). Its dark pixels (RGB mean < 40) get alpha
    1 - (1 - a) ** shadow_k: a darker stroke and shadow, the body untouched. 32 x 32."""
    import numpy as np
    d, n = ART['WoR_HUD_v_needle']
    im = Image.open(os.path.join(d, n + '.png')).convert('RGBA')
    if direction == 'down':
        im = im.rotate(180)
    a = np.asarray(im).astype(float)
    dark = a[..., :3].mean(2) < 40
    al = a[..., 3] / 255
    al[dark] = 1 - (1 - al[dark]) ** SPIKE_NEEDLE['shadow_k']
    a[..., 3] = al * 255
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8), 'RGBA')


def _spike_212b(direction):
    """2.12 (mock_vocal_wor_v3 item 4): the arrowhead at WoR's size (_spike_geom), centred, its base SPIKE_ROOM below the
    sprite's top, over WoR's dark rim on the line (black, SPIKE_RIM: w wide, from `out` beyond the base to `inn` inside
    it, alpha a, blurred), so it draws the mock's darkening and arrow in one sprite. 'up' = flipped."""
    import numpy as np
    from scipy import ndimage
    kx, ky, (bx0, bx1, by0, by1), im = _spike_geom()
    SW, SH = _spike_dims_212b()
    P = SPIKE_PX
    H, W = int(round(SH * P)), int(round(SW * P))
    r = SPIKE_RIM
    rim = np.zeros((H, W))
    x0, x1 = (SW - r['w']) / 2 * P, (SW + r['w']) / 2 * P
    rim[int(round((SPIKE_ROOM - r['out']) * P)):int(round((SPIKE_ROOM + r['inn']) * P)), int(round(x0)):int(round(x1))] = r['a']
    rim = ndimage.gaussian_filter(rim, r['blur'] * P)
    out = Image.fromarray(np.dstack([np.zeros((H, W, 3)), rim * 255]).round().clip(0, 255).astype(np.uint8), 'RGBA')
    aw, ah = int(round(im.shape[1] * kx * P)), int(round(im.shape[0] * ky * P))
    arrow = _spike_211('down').resize((aw, ah), Image.LANCZOS)
    a = np.asarray(arrow).astype(float)
    a[..., :3] *= SPIKE_RGB_K
    arrow = Image.fromarray(a.round().clip(0, 255).astype(np.uint8), 'RGBA')
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    layer.paste(arrow, (int(round((SW / 2 - (bx0 + bx1) / 2 * kx) * P)), int(round((SPIKE_ROOM - by0 * ky) * P))))
    out.alpha_composite(layer)
    return out if direction == 'down' else out.transpose(Image.FLIP_TOP_BOTTOM)


def _glow_tex(Vrows, Ex, box, rows0, tex_w=256, rgb=None, gain=1.0):
    """2.12: an additive glow sprite over canvas `box` (x0, y0, x1, y1), 1 texel a unit down: colour Vrows (RGB by canvas
    row, rows0 = its first row) x Ex (along x, by canvas column): rgb = the row's colour at full brightness, alpha its
    strength. 2.16: rgb given = one colour throughout (the strength alone from Vrows), alpha x gain"""
    import numpy as np
    x0, y0, x1, y1 = box
    h = int(round(y1 - y0))
    ys = y0 + np.arange(h) + 0.5
    rows = np.stack([np.interp(ys, rows0 + np.arange(len(Vrows)) + 0.5, Vrows[:, c], left=0, right=0) for c in range(3)], 1)
    xs = x0 + (np.arange(tex_w) + 0.5) / tex_w * (x1 - x0)
    ex = np.clip(np.interp(xs, np.arange(len(Ex)) + 0.5, Ex, left=0, right=0), 0, None)
    pk = rows.max(1)
    if rgb is None:
        col = np.where(pk[:, None] > 0.5, rows / np.maximum(pk[:, None], 1e-6) * 255, 0)
    else:
        col = np.broadcast_to(np.array(rgb, float), rows.shape)
    al = np.clip(pk[:, None] * ex[None, :] * gain, 0, 255)
    return Image.fromarray(np.dstack([np.repeat(col[:, None, :], tex_w, 1), al]).round().clip(0, 255).astype(np.uint8), 'RGBA')


def _sp_glow(polish=True):
    """2.12 (mock_vocal_wor_v3 item 10): WoR's star power glow on the top line, WoR's SP-minus-normal profile (Tv, rows
    40..100) along its envelope (Ex: 0 left of the panel's edge x 388, fading out by ~1240) over SP_GLOW_BOX. 2.16
    (polish 4.1): saturated cyan (SP_GLOW_RGB); polish=False: 2.12's mint"""
    import numpy as np
    c = v3_cal()
    Tv = c['Tv'].copy()
    Tv[:40], Tv[101:] = 0, 0
    Ex = c['Ex'].copy()
    Ex[:388] = 0
    if not polish:
        return _glow_tex(Tv, Ex, SP_GLOW_BOX, 0)
    return _glow_tex(Tv, Ex, SP_GLOW_BOX, 0, rgb=SP_GLOW_RGB, gain=SP_GLOW_GAIN['top'])


def _sp_low_glow(polish=True):
    """2.12: WoR's star power glow under the lyrics (Lv from row 200, along El) over SP_LOW_BOX. 2.16: cyan, 1.24x"""
    c = v3_cal()
    Lv = c['Lv'].copy()
    Lv[:200] = 0
    if not polish:
        return _glow_tex(Lv, c['El'], SP_LOW_BOX, 0)
    return _glow_tex(Lv, c['El'], SP_LOW_BOX, 0, rgb=SP_GLOW_RGB, gain=SP_GLOW_GAIN['low'])


def _sp_glow_211():
    """(2.11) WoR's star power glow on the top line: sidebar01_glow01 (white, its shape in alpha) turned -90 deg (bright end
    left), from SP_GLOW_U0 to the right end of a SP_GLOW_TEX_W x 64 texture (the whole canvas width), in SP_GLOW_RGB."""
    a = Image.open(SP_GLOW_SRC).convert('RGBA').rotate(-90, expand=True).getchannel('A')   # bright end left
    a = a.point(lambda v: min(255, int(v * SP_GLOW_GAIN)))
    x0 = int(round(SP_GLOW_TEX_W * SP_GLOW_U0))
    full = Image.new('L', (SP_GLOW_TEX_W, a.height), 0)
    full.paste(a.resize((SP_GLOW_TEX_W - x0, a.height), Image.LANCZOS), (x0, 0))
    a = full
    return Image.merge('RGBA', [Image.new('L', a.size, c) for c in SP_GLOW_RGB] + [a])


def _star():
    """WoR's Star03 for the star power comet's spinning star: its luminance as alpha on white, 64 x 64. Its inside is a
    flat 63 (a faint fill), taken out (user: "only stroke, no fill"). 2.09 (mock_star_v1): only the inside (flood-filled
    from the centre) is taken out; 2.04-2.08 subtracted 63 everywhere, which also cut the stroke's soft outer glow off
    (a thin, aliased, uneven stroke)."""
    import numpy as np
    a = np.asarray(Image.open(STAR_SRC).convert('L')).astype(float)
    h, w = a.shape
    inside = np.zeros_like(a, bool)
    stack = [(h // 2, w // 2)]
    while stack:
        y, x = stack.pop()
        if 0 <= y < h and 0 <= x < w and not inside[y, x] and a[y, x] <= 72:
            inside[y, x] = True
            stack += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    out = a.copy()
    out[inside] = 0.0
    edge = np.zeros_like(inside)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            edge |= np.roll(np.roll(inside, dy, 0), dx, 1)
    ring = edge & ~inside                                    # the stroke's inner edge: the fill level off (no step)
    out[ring] = np.clip(a[ring] - 63, 0, 255) * 255 / 192
    lum = Image.fromarray(out.clip(0, 255).astype(np.uint8)).resize((64, 64), Image.LANCZOS)
    return Image.merge('RGBA', [Image.new('L', lum.size, 255)] * 3 + [lum])


def _star_spr():
    """the star power star sprite (2.11, mock_star_blur_v1 D): _star's alpha centred on a STAR_SPR_CANVAS x canvas
    (128 px), the soft and glow copies (gaussian, in units on screen: the canvas is STAR_SPR_DIMS units wide) summed with
    their lights; -> (RGBA white + alpha, peak). The sum peaks at 1.0 (an alpha can carry it whole: no scaling)"""
    import numpy as np
    from scipy import ndimage
    a = np.asarray(_star().getchannel('A')).astype(float) / 255
    n = a.shape[0] * STAR_SPR_CANVAS
    c = np.zeros((n, n))
    o = (n - a.shape[0]) // 2
    c[o:o + a.shape[0], o:o + a.shape[1]] = a
    px_u = n / STAR_SPR_DIMS                                  # texture px a unit
    out = sum(g * ndimage.gaussian_filter(c, sg * px_u) for sg, g in (STAR_SOFT, STAR_GLOW))
    k = float(out.max())
    assert k <= 1.0 + 1e-6, k                                 # over 1 the alpha would clip the star's light
    alpha = Image.fromarray((out * 255).round().clip(0, 255).astype(np.uint8))
    return Image.merge('RGBA', [Image.new('L', alpha.size, 255)] * 3 + [alpha]), k


def star_texture_pngs(out_dir):
    """[(texture key, png)] for the gem paks: the star power comet's star (STAR_TEX_PATH)."""
    import zlib
    os.makedirs(out_dir, exist_ok=True)
    p = os.path.join(out_dir, 'wor_hud_vstar.png')
    _star().save(p)
    return [(~zlib.crc32(STAR_TEX_PATH.lower().encode()) & 0xffffffff, p)]


def star_material_group(spark_group):
    """The star's material: WoR's spark material group (ImmediateMode_UI, UI_Col_Tex_2D, Add) renamed, on STAR_TEX_PATH."""
    import re
    g = spark_group.replace('StructQBKey name = sys_Particle_Spark01_sys_Particle_Spark01', f'StructQBKey name = {STAR_MAT}')
    g = re.sub(r'textureproperty = \S+', lambda m: 'textureproperty = ' + STAR_TEX_PATH, g)
    assert STAR_MAT in g and 'wor_hud_vstar.dds' in g
    return g


NOTE_S = 4                                                   # note textures are drawn at 4x, then downsampled


def _note_k(i):
    """band i's texels per canvas unit in the 4x drawing: (along the note at the band's middle length, across it)"""
    mid = NOTE_BANDS[i] * 2 ** 0.25                          # geometric middle of the band
    return NOTE_W / mid * NOTE_S, 32 / (NOTE_H_CANVAS * 32 / 17) * NOTE_S


def _note_outline(i):
    """Band i's outline in the 4x drawing: (edge_x, edge_y, box), box = the outer rectangle's inclusive pixels.
    2.05: NOTE_H_K of the DE's tube rows 7..24 about their middle, the end walls NOTE_EDGE_X wide, the top and bottom
    NOTE_EDGE_Y, the ends NOTE_END_INSET units in from the sprite's ends."""
    W, S = NOTE_W, NOTE_S
    kx, ky = _note_k(i)
    edge_y = max(1, round(NOTE_EDGE_Y * ky))
    edge_x = max(1, round(NOTE_EDGE_X * kx))
    inset = round(min(NOTE_END_INSET, NOTE_END_INSET_MAX * NOTE_BANDS[i] * 2 ** 0.25) * kx)
    cy, half = (7 + 24) * S / 2, (24 - 7) * S / 2 * NOTE_H_K
    return edge_x, edge_y, (edge_x // 2 + inset, round(cy - half), W * S - 1 - edge_x // 2 - inset, round(cy + half))


def note_interior(i):
    """The inside of band i's rectangle (between the inner edges of its walls), as fractions of the note sprite:
    (left, right) of its width and (top, bottom) of its height, 0 = the sprite's left / top edge. The sung-note fill
    is laid over exactly this (plugin kVNoteIn*)."""
    ex, ey, (x0, y0, x1, y1) = _note_outline(i)
    w, h = NOTE_W * NOTE_S, 32 * NOTE_S
    return (x0 + ex + 1) / w, (x1 - ex) / w, (y0 + ey + 1) / h, (y1 - ey) / h


def note_fill_span(i):
    """2.07: the hit fill's reach along band i's sprite (left, right fractions): 2.05's rectangle inside (256 texels,
    the ends 1.5 units in, end walls 1.8), so the 2.06 / 2.07 outline (ends 5 units in) doesn't shorten the fill."""
    W, S = 256, NOTE_S
    kx = W / (NOTE_BANDS[i] * 2 ** 0.25) * S
    ex, inset = max(1, round(1.8 * kx)), round(1.5 * kx)
    x0, x1 = ex // 2 + inset, W * S - 1 - ex // 2 - inset
    return (x0 + ex + 1) / (W * S), (x1 - ex) / (W * S)


NOTE_OUTLINE_216 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'note_outline_216.npz')
# 2.18 (mock_note_height_v1 row A, user "Build A + B"): WoR's walls, ~1 unit thinner about the same centres (outer 14.64
# -> 13.72, hole 4.72 -> 5.8): tools/note_outline_218.py re-solves 2.16's texels thinned x0.77 about each wall's centre,
# and the end walls' span across the note (end_y / end_ramp) with them. The 2.16 data stays for reference.
NOTE_OUTLINE_218 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'note_outline_218.npz')
NOTE_RGB_216 = (255, 248, 50)                                # 4.8: WoR's outline yellow (2.12's drew 244,228,37)
_NO216 = {}


def note_outline_216():
    """the note outline's solved texels (2.18's since 2.18; the name kept from 2.16)"""
    import numpy as np
    if not _NO216:
        with np.load(NOTE_OUTLINE_218) as d:
            _NO216.update({k: d[k] for k in d.files})
    return _NO216


def _note(i):
    """2.16 (polish 4.8, approved as mocked: mock_polish_v1.note_outline): band i's texture with the outline solved by
    tools/note_outline_216.py (tools/data/note_outline_216.npz), so the game draws the mock's remap of our 2.12 outline:
    the top / bottom walls' 32 texels (lum, rows across the sprite), the end walls' profile (lum by signed distance from
    the wall's centre, + toward the note's middle), all in NOTE_RGB_216. Layout as 2.12's (_note_212): the top / bottom
    walls end on the end walls, the end walls span the walls' rows (ywin)."""
    import numpy as np
    c = note_outline_216()
    W, H = NOTE_W, 32
    L = NOTE_BANDS[i] * 2 ** 0.25
    inset = min(NOTE_END_INSET, NOTE_END_INSET_MAX * L)
    xs = (np.arange(W) + 0.5) / W * L
    qh = NOTE_H_CANVAS * 32 / 17 * NOTE_QK
    ys = (np.arange(H) + 0.5 - 16) * qh / 32
    xe0, xe1 = inset + NOTE_WALL_DX, L - inset - NOTE_WALL_DX
    win = np.clip(np.minimum(xs - xe0, xe1 - xs) / 1.0 + 0.5, 0, 1)
    top = c['texels'][:, None] * win[None, :]
    ed, ev = c['end_d'], c['end_v']
    hh = np.interp(xs - xe0, ed, ev, left=0, right=0) + np.interp(xe1 - xs, ed, ev, left=0, right=0)
    # 2.18: the end walls' span scaled with the thinner walls (2.16: 4.66 + 0.9, 1.2)
    ywin = np.clip((float(c.get('end_y', 4.66 + 0.9)) - np.abs(ys)) / float(c.get('end_ramp', 1.2)), 0, 1)
    lum = np.clip(np.maximum(top, hh[None, :] * ywin[:, None]), 0, 255)
    rgb = np.broadcast_to(np.array(NOTE_RGB_216, float), (H, W, 3))
    return Image.fromarray(np.dstack([rgb, lum]).round().astype(np.uint8), 'RGBA')


def _note_212(i):
    """2.12 (mock_vocal_wor_v3 item 6, mock_vocal_wor_v2.prof_tex): band i's texture drawn from WoR's measured profiles
    (no outline fitting): V = the vertical cross-section through a note's middle (Q units from its centre, RGB, both
    walls; calibrated so the game's note measures as WoR's), Hw = the end wall's profile (DQN units, peak 1) at
    NOTE_END_HPEAK of the top / bottom walls' brightness (user: the ends "As WoR"). One texel = the sprite's 1/32
    (NOTE_QK x the tube's 32/17 x NOTE_H_CANVAS units tall), NOTE_W across the band's middle length."""
    import numpy as np
    c = v3_cal()
    V, Hn, Q, DQ = c['V'], c['Hw'], c['Q'], c['DQN']
    W, H = NOTE_W, 32
    L = NOTE_BANDS[i] * 2 ** 0.25
    inset = min(NOTE_END_INSET, NOTE_END_INSET_MAX * L)
    xs = (np.arange(W) + 0.5) / W * L
    qh = NOTE_H_CANVAS * 32 / 17 * NOTE_QK
    ys = (np.arange(H) + 0.5 - 16) * qh / 32
    vy = np.stack([np.interp(ys, Q, V[:, k], left=0, right=0) for k in range(3)], 1)
    xe0, xe1 = inset + NOTE_WALL_DX, L - inset - NOTE_WALL_DX
    win = np.clip(np.minimum(xs - xe0, xe1 - xs) / 1.0 + 0.5, 0, 1)        # the top / bottom walls end on the end walls
    top = vy[:, None, :] * win[None, :, None]
    peak = V[np.abs(Q) <= 6].max(0)
    half = DQ >= 0
    hh = np.interp(np.abs(xs - xe0), DQ[half], Hn[len(DQ) // 2:], right=0) + np.interp(np.abs(xs - xe1), DQ[half], Hn[len(DQ) // 2:], right=0)
    ywin = np.clip((4.66 + 0.9 - np.abs(ys)) / 1.2, 0, 1)
    end = hh[None, :, None] * NOTE_END_HPEAK * peak[None, None, :] * ywin[:, None, None]
    val = np.maximum(top, end)
    a = np.clip(val.max(2) / 255, 0, 1)
    rgb = np.where(a[..., None] > 0.004, val / np.maximum(a[..., None], 0.004), 0)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).round().astype(np.uint8), 'RGBA')


def _note_211(i):
    """(2.11) Note texture for length band i: the DE's 32-row profile (tube rows 7..24) as WoR's yellow outline with a warm
    blur, sized for a note of the band's middle length.
    2.05 (user 2026-11-10: "slightly thinner, with the left and right borders being thinner than top and bottom, those
    borders are slightly blurrier too"; mock_minor_v1 F approved): the blurs in canvas units on both axes (the sprite is
    stretched along the note, so texels differ per axis): NOTE_GLOW_BLUR glow, NOTE_WALL_BLUR on the walls."""
    from PIL import ImageDraw, ImageFilter
    W, H = NOTE_W, 32
    S = NOTE_S
    kx, ky = _note_k(i)
    edge_x, edge_y, box = _note_outline(i)
    big = (W * S, H * S)

    def outline(ex, ey):
        m = Image.new('L', big, 0)
        dr = ImageDraw.Draw(m)
        x0, y0, x1, y1 = box
        dr.rectangle((x0, y0, x1, y0 + ey), fill=255)
        dr.rectangle((x0, y1 - ey, x1, y1), fill=255)
        dr.rectangle((x0, y0, x0 + ex, y1), fill=255)
        dr.rectangle((x1 - ex, y0, x1, y1), fill=255)
        return m

    def blur(m, sigma):
        sx, sy = sigma if isinstance(sigma, tuple) else (sigma, sigma)
        return m.filter(ImageFilter.GaussianBlur((sx * kx, sy * ky)))

    def layer(rgb, m):
        return Image.merge('RGBA', [Image.new('L', big, c) for c in rgb] + [m])
    glow = blur(outline(round(edge_x + NOTE_GLOW_GROW[0] * kx), round(edge_y + NOTE_GLOW_GROW[1] * ky)), NOTE_GLOW_BLUR)
    out = layer(NOTE_GLOW, glow.point(lambda v: min(255, int(v * NOTE_GLOW_GAIN))))
    out.alpha_composite(layer(NOTE_RGB, blur(outline(edge_x, edge_y), NOTE_WALL_BLUR)))
    core = blur(outline(max(1, round(max(0.3, NOTE_EDGE_X / 3) * kx)), max(1, round(max(0.3, NOTE_EDGE_Y / 3) * ky))), 0.15)
    out.alpha_composite(layer(NOTE_CORE, core.point(lambda v: v // 2)))
    return out.resize((W, H), Image.LANCZOS)


def _shade(w, h, top, left, gloss, blur):
    """An inner shadow for a w x h canvas box (8 texels per unit): dark at the top (and left) edges, blurred, with an
    optional white gloss across the top half."""
    from PIL import ImageDraw, ImageFilter
    S = 8
    W, H = round(w * S), round(h * S)
    m = Image.new('L', (W + 16 * S, H + 16 * S), 255)
    ImageDraw.Draw(m).rectangle((8 * S + left * S, 8 * S + top * S, 8 * S + W - S, 8 * S + H - S), fill=0)
    m = m.filter(ImageFilter.GaussianBlur(blur * S)).crop((8 * S, 8 * S, 8 * S + W, 8 * S + H))
    out = Image.merge('RGBA', [Image.new('L', (W, H), 0)] * 3 + [m.point(lambda v: int(v * 0.85))])
    if gloss:
        g = Image.new('L', (W, H), 0)
        dr = ImageDraw.Draw(g)
        for y in range(round(12 / 25 * H)):
            dr.line((2 * S, S + y, W - 2 * S, S + y), fill=int(150 * (1 - y / (12 / 25 * H)) ** 1.3))
        out.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 255)] * 3 + [g]))
    return out


def _sp_fill():
    """The vocalist's star power fill: WoR's colours across the strip (SP_PROFILE, top to bottom), the same along it;
    opaque. Laid out for the turned segments: texture rows run along the strip, columns across it (top of the strip on
    the right: child (x, y) -> screen (y, -x))."""
    import numpy as np
    prof = np.array(SP_PROFILE, np.float32)
    h, w = 32, 64                                              # across, along (before turning)
    ys = np.linspace(0, len(prof) - 1, h)
    rows = np.stack([[np.interp(y, range(len(prof)), prof[:, c]) for c in range(3)] for y in ys])
    rgb = np.repeat(rows[:, None, :], w, 1)
    im = Image.fromarray(np.dstack([rgb, np.full((h, w), 255.0)]).astype(np.uint8), 'RGBA')
    return im.transpose(Image.ROTATE_270)                      # strip top -> texture right column


def _sp_tip():
    """A soft white blob for the fill's end."""
    from PIL import ImageDraw, ImageFilter
    im = Image.new('RGBA', (64, 64), (255, 255, 255, 0))
    a = Image.new('L', (64, 64), 0)
    ImageDraw.Draw(a).ellipse((14, 14, 50, 50), fill=255)
    im.putalpha(a.filter(ImageFilter.GaussianBlur(6)))
    return im


def _bg_tex():
    """2.16 (polish 4.4): the highway's background (bG: root y 34, 104 tall) as WoR's: black, its opacity by canvas row
    1 - t, t = BG_T_TOP down to BG_T_Y, easing to 1 - HIGHWAY_BG_ALPHA over BG_T_RUN units ((1 - dy / run)^1.5)"""
    import numpy as np
    H = 128
    y = 34.0 + CANVAS_Y0 - DRAW_DY + (np.arange(H) + 0.5) / H * 104.0
    flat = 1.0 - HIGHWAY_BG_ALPHA
    t = flat + (BG_T_TOP - flat) * np.clip(1.0 - (y - BG_T_Y) / BG_T_RUN, 0, 1) ** 1.5
    a = np.zeros((H, 8, 4))
    a[..., 3] = ((1.0 - t) * 255)[:, None]
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8), 'RGBA')


def _outline_tex(top):
    """2.16 (polish 4.5): WoR's outline with its bright rows (OUTLINE_LINE) x LINE_K; top: (4.4) the shadow rows under
    it (OUTLINE_SHADOW) clear, as WoR's top line has none"""
    import numpy as np
    a = np.asarray(_png(OUTLINE_TEX)).astype(float)
    a[OUTLINE_LINE[0]:OUTLINE_LINE[1], :, :3] *= LINE_K
    if top:
        a[OUTLINE_SHADOW[0]:OUTLINE_SHADOW[1], :, 3] = 0
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8), 'RGBA')


def _lyric_band_rows():
    """2.16 (polish 4.14): the band's opacity by canvas row, from its top row (the 2.15 band's) to its soft bottom"""
    import numpy as np
    top = int(np.floor(LYRIC_BAND_Y - LYRIC_BAND_H / 2 + CANVAS_Y0 - DRAW_DY + 0.5))
    n = int(round(LYRIC_BAND_H)) - len(LYRIC_BAND_SOFT)
    rows = top + np.arange(n)
    a0, a1, y0, run = LYRIC_BAND_SHADE
    a = a1 + (a0 - a1) * np.clip(1.0 - (rows - y0) / run, 0, 1)
    soft = a[-1] * np.array(LYRIC_BAND_SOFT)
    return np.concatenate([rows, top + n + np.arange(len(soft))]), np.concatenate([a, soft])


def _lyric_band_tex():
    """2.16: the lyric band, black, the shading of _lyric_band_rows in alpha over its LYRIC_BAND_H units (8 x 64)"""
    import numpy as np
    H = 64
    rows, a = _lyric_band_rows()
    y0 = LYRIC_BAND_Y - LYRIC_BAND_H / 2 + CANVAS_Y0 - DRAW_DY
    y = y0 + (np.arange(H) + 0.5) / H * LYRIC_BAND_H
    al = np.interp(y, rows + 0.5, a)
    out = np.zeros((H, 8, 4))
    out[..., 3] = (al * 255)[:, None]
    return Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA')


def _pmark_tex():
    """2.16 (polish 4.6): the phrase-end bar's alpha down its PMARK_ROOT[1] units, white (8 x 256): 0 above drawn row
    PMARK_ROWS[0], 1 to [1], linear to 0 at [2]; each texel the mean over its rows, so the hard start falls between texels
    as a partial one, not a shifted step"""
    import numpy as np
    H, sub = 256, 16
    y0 = PMARK_ROOT[0] + CANVAS_Y0 - DRAW_DY                       # the bar's top edge, drawn (canvas row)
    y = y0 + (np.arange(H * sub) + 0.5) / (H * sub) * PMARK_ROOT[1]
    a = np.where(y < PMARK_ROWS[0], 0.0, np.clip((PMARK_ROWS[2] - y) / (PMARK_ROWS[2] - PMARK_ROWS[1]), 0, 1))
    al = a.reshape(H, sub).mean(1)
    out = np.full((H, 8, 4), 255.0)
    out[..., 3] = (al * 255)[:, None]
    return Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA')


def swell_fw(d):
    """4.9: the sung fill's glow FWHM (bar included, units) at d units behind the now line"""
    import numpy as np
    t = np.clip((np.asarray(d, float) - SWELL_D[0]) / (SWELL_D[1] - SWELL_D[0]), 0, 1)
    return SWELL_FW[0] + (SWELL_FW[1] - SWELL_FW[0]) * t


def _fill_light(dy):
    """the fill's light (alpha x its grey, _fill_tex + _grey_by_alpha) at dy units from its box's middle"""
    import numpy as np
    col = np.asarray(_fill_tex(0)).astype(float)[:, 0, 3] / 255
    h = len(col)
    fh = fill_height()
    y = (np.arange(h) + 0.5) / h * (fh + 2 * FILL_PAD) - FILL_PAD - fh / 2
    lv, g = _fill_grey()
    light = col * np.interp(col, lv, g, left=g[0], right=g[-1])
    return np.interp(np.abs(dy), np.abs(y[h // 2:]), light[h // 2:], right=0.0)


def _swell_tex(j):
    """2.16 (polish 4.9): a swell piece for FWHM SWELL_FWS[j] (32 x 128, white): across, a tent over the sprite's 2
    SWELL_STEP; down, over the fill's box + SWELL_PAD each side, the glow (1 to the fill's solid edge, SWELL_SOLID, then
    a Gaussian with half max (FWHM - box) / 2 further out) minus the fill's own light (Add: fill + piece = max of both)"""
    import numpy as np
    W, H = 32, 128
    fh = fill_height()
    sh = fh + 2 * SWELL_PAD
    dy = (np.arange(H) + 0.5) / H * sh - sh / 2
    light = _fill_light(dy)
    yy = np.linspace(0, fh / 2 + FILL_PAD, 2001)
    edge = yy[np.argmax(_fill_light(yy) < SWELL_SOLID)]               # the solid edge, units from the middle
    hw = max(0.3, (SWELL_FWS[j] - 2 * edge) / 2)                       # the mock: (FWHM - solid bar) / 2, at least 0.3
    out_d = np.maximum(np.abs(dy) - edge, 0.0)
    glow = np.exp(-0.5 * (out_d / (hw / 1.1774)) ** 2)
    p = np.clip(glow - light, 0, 1)
    tent = 1 - np.abs((np.arange(W) + 0.5) / W * 2 - 1)
    out = np.full((H, W, 4), 255.0)
    out[..., 3] = 255 * p[:, None] * tent[None, :]
    return Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA')


def _ring_tex(k):
    """2.16 (polish 4.10): the star power fill's ring, white: k 0 the top / bottom bars (8 x 64 over the fill's box:
    RING_W at each edge), 1 / 2 the ends (solid)"""
    import numpy as np
    if k:
        return Image.new('RGBA', (8, 8), (255, 255, 255, 255))
    H, sub = 64, 16
    fh = fill_height()
    y = (np.arange(H * sub) + 0.5) / (H * sub) * fh
    a = ((y < RING_W) | (y > fh - RING_W)).astype(float).reshape(H, sub).mean(1)
    out = np.full((H, 8, 4), 255.0)
    out[..., 3] = (a * 255)[:, None]
    return Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA')


def _fit_x(tex, box):
    """the canvas x of texel coordinate 0 and the units a texel of _fit(.., tex, box)"""
    im = _png(tex)
    bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox() or (0, 0) + im.size
    sx = (box[2] - box[0]) / (bb[2] - bb[0])
    return box[0] - bb[0] * sx, sx


def _mb_span():
    """2.16 (polish 4.15): the meter's left edge and its first separator (canvas x, the meter art's MB_SEP_U)"""
    x0, sx = _fit_x('WoR_HUD_v_health', HEALTH)
    return HEALTH[0], x0 + MB_SEP_U * sx


def _mb_src(x):
    """2.16 (polish 4.15): where a canvas x of the widened meter was: MB_DX more left of the meter's left edge, the red
    lamp's span stretched over [left + MB_DX, separator], nothing moved right of it"""
    import numpy as np
    xl, xs = _mb_span()
    return np.interp(x, [xl + MB_DX - 1e4, xl + MB_DX, xs, xs + 1e4], [xl - 1e4, xl, xs, xs + 1e4])


def _mb_dst(x):
    """the inverse of _mb_src"""
    import numpy as np
    xl, xs = _mb_span()
    return np.interp(x, [xl - 1e4, xl, xs, xs + 1e4], [xl + MB_DX - 1e4, xl + MB_DX, xs, xs + 1e4])


def _lamp_box(c, widened=True):
    """lamp c's box (the lit lamp art's opaque box on the canvas); 2.16: the red one stretched with the meter (4.15)"""
    s = _texel_scale('WoR_HUD_v_health', HEALTH)
    gx, gy = _centre(GREEN)
    gw, gh = GREEN[2] - GREEN[0], GREEN[3] - GREEN[1]
    cx = gx + LAMP_DX[c] * s
    box = (cx - gw / 2, gy - gh / 2, cx + gw / 2, gy + gh / 2)
    if widened:
        box = (float(_mb_dst(box[0])), box[1], float(_mb_dst(box[2])), box[3])
    return box


def _warp_cols(im, x_old, x_new, src):
    """im's columns resampled: the texel at canvas x under placement x_new shows what placement x_old showed at
    src(x). A placement = (canvas x of texel coordinate 0, units a texel). Premultiplied linear sampling, clear
    outside the old texture"""
    import numpy as np
    a = np.asarray(im).astype(float)
    pm = np.concatenate([a[..., :3] * a[..., 3:] / 255.0, a[..., 3:]], -1)
    w = a.shape[1]
    x = x_new[0] + (np.arange(w) + 0.5) * x_new[1]
    u = (src(x) - x_old[0]) / x_old[1] - 0.5
    i0 = np.floor(u).astype(int)
    f = (u - i0)[None, :, None]

    def col(i):
        return np.where(((i >= 0) & (i < w))[None, :, None], pm[:, np.clip(i, 0, w - 1)], 0.0)
    out = col(i0) * (1 - f) + col(i0 + 1) * f
    al = out[..., 3:]
    rgb = np.where(al > 1e-3, out[..., :3] / np.maximum(al, 1e-3) * 255.0, 0.0)
    return Image.fromarray(np.dstack([rgb, al]).round().clip(0, 255).astype(np.uint8), 'RGBA')


def _meter_widened(out):
    """2.16 (polish 4.15): the meter art and its sheen with the red lamp's span stretched (_mb_src), their sprites where
    they were; the lit red lamp stretched the same way over its widened box (_lamp_box)"""
    for tex, box in (('WoR_HUD_v_health', HEALTH), ('WoR_HUD_v_sheen', SHEEN)):
        p = _fit_x(tex, box)
        out[tex] = _warp_cols(out[tex], p, p, _mb_src)
    out['WoR_HUD_v_red'] = _warp_cols(out['WoR_HUD_v_red'], _fit_x('WoR_HUD_v_red', _lamp_box('red', False)),
                                      _fit_x('WoR_HUD_v_red', _lamp_box('red')), _mb_src)


def textures():
    out = {name: _png(name) for name in ART}
    out[OUTLINE_TEX] = _outline_tex(False)                          # 2.16 (polish 4.5)
    out[OUTLINE_TOP_TEX] = _outline_tex(True)                       # 2.16 (4.4): no shadow under the top line
    out[BG_TEX] = _bg_tex()                                         # 2.16 (4.4)
    _meter_widened(out)                                             # 2.16 (4.15)
    out[SP_FILL] = _sp_fill()
    out[SP_TIP_TEX] = _sp_tip()
    out[PAINT_TEX] = _paint_tex()
    out.update({FILL_TEXS[i]: _grey_by_alpha(_fill_tex(i)) for i in range(len(FILL_TEXS))})     # 2.12: WoR's edges
    out.update({SWELL_TEX[j]: _swell_tex(j) for j in range(len(SWELL_TEX))})      # 2.16 (polish 4.9)
    out.update({RING_TEX[k]: _ring_tex(k) for k in range(len(RING_TEX))})          # 2.16 (4.10)
    out[PMARK_TEX] = _pmark_tex()                                                  # 2.16 (4.6)
    out[NOW_HALO_TEX] = _now_halo(NOW_HALO_RGB, NOW_HALO_W, NOW_HALO_PROF)
    out[NOW_G_HALO_TEX] = _now_ghalo()                               # 2.12: one-sided
    out[SP_BG_TEX] = Image.new('RGBA', (8, 8), SP_BG_RGB + (round(255 * SP_BG_A),))
    out[LYRIC_BAND_TEX] = _lyric_band_tex()                         # 2.16 (polish 4.14): WoR's shading (2.15: flat)
    out[STAR_SPR_TEX] = _star_spr()[0]
    out[SPK_SRC_TEX] = Image.new('RGBA', (8, 8), (0, 0, 0, 0))
    for k, name in zip('lmr', SPK_TEX):
        out[name] = _spk_piece(k)
    out[SPK_TEX[3]] = _spk_fill()
    for i in range(NOW_FRAMES):
        out[NOW_TEX[i]] = _lightning(NOW_CORE, NOW_GLOW, 11 + i, NOW_ZIG['g'])
        out[NOW_SP_TEX[i]] = _lightning(NOW_SP_CORE, NOW_SP_GLOW, 11 + i, NOW_ZIG['sp'])
    out.update({SPIKE_TEX[k]: _spike(k) for k in SPIKE_TEX})     # 2.12c: WoR's needle, 32 x 32
    out[SP_GLOW_TEX] = _sp_glow()
    out[SP_LOW_TEX] = _sp_low_glow()                                 # 2.12: under the lyrics
    # 2.12 (mock_vocal_wor_v3 item 3): the dividers dark, as WoR's
    dv = out['WoR_HUD_v_div']
    out['WoR_HUD_v_div'] = Image.merge('RGBA', [b.point(lambda v: int(round(v * DIV_K))) for b in dv.split()[:3]] + [dv.split()[3]])
    out.update({SP_BOLT_TEX[i]: _sp_bolt(31 + i) for i in range(SP_BOLT_FRAMES)})
    out.update({NOTE_TEX[i]: _note(i) for i in range(len(NOTE_TEX))})
    out[METER_SHADE] = _shade(HEALTH[2] - HEALTH[0] - MB_DX, HEALTH[3] - HEALTH[1], 1.0, 1.0, True, 1.2).resize((512, 128), Image.LANCZOS)
    out[LAMP_SHADE] = _shade(GREEN[2] - GREEN[0], GREEN[3] - GREEN[1], 2.5, 1.0, False, 2.6).resize((128, 128), Image.LANCZOS)
    out.update({MULT_TEX[n]: _mult_image(n, n) for n in MULT_TEX})
    out.update({MULT_SP_TEX[n]: _mult_image(n, 'sp') for n in MULT_SP_TEX})
    out.update({GRADE_TEX[i]: _grade_image(i) for i in range(len(GRADES))})
    out[GET_READY_TEX] = _get_ready_image()
    return out


def sources():
    s = {name: {'src': os.path.join(d, n + '.png'), 'box': None, 'flip': False} for name, (d, n) in ART.items()}
    for name in NOW_TEX + NOW_SP_TEX + list(SPIKE_TEX.values()) + NOTE_TEX + SP_BOLT_TEX + [
            SP_GLOW_TEX, SP_LOW_TEX, METER_SHADE, LAMP_SHADE, SP_FILL, SP_TIP_TEX, PAINT_TEX, SPK_SRC_TEX, NOW_HALO_TEX, NOW_G_HALO_TEX, SP_BG_TEX, LYRIC_BAND_TEX, STAR_SPR_TEX,
            BG_TEX, OUTLINE_TOP_TEX, PMARK_TEX] + SPK_TEX + \
            FILL_TEXS + SWELL_TEX + RING_TEX:
        s[name] = {'src': 'generated (tools/wor_vocals.py)', 'box': None, 'flip': False}
    for n in MULT_TEX:
        s[MULT_TEX[n]] = {'src': 'fontgrid_text_a1 + fontgrid_numeral_A1_b', 'text': f'x{n}', 'style': str(n), 'box': None, 'flip': False}
    for n in MULT_SP_TEX:
        s[MULT_SP_TEX[n]] = {'src': 'fontgrid_text_a1 + fontgrid_numeral_A1_b', 'text': f'x{n}', 'style': 'sp', 'box': None, 'flip': False}
    s[GET_READY_TEX] = {'src': 'fontgrid_title_a1', 'text': GET_READY_TEXT, 'box': None, 'flip': False}
    for i, (word, rgb) in enumerate(GRADES):
        s[GRADE_TEX[i]] = {'src': 'fontgrid_text_a1', 'text': word, 'rgb': list(rgb), 'box': None, 'flip': False}
    return s


def theme_extra():
    """The vocalist's multiplier images (normal / star power) for semultipliernixie, and the note textures read by the
    DE's per-theme vocal setup (0x74586fa3: sung c5e00a8d, connector f6faf84b). The lyric font field is set by
    build.py: the copied WT+ row may already have one."""
    out = ''
    for key, names in (('112feba3', [MULT_TEX[n] for n in (1, 2, 3, 4)]),
                       ('bc95780d', [MULT_SP_TEX[n] for n in (2, 4, 6, 8)])):
        out += (f'\t\t\t\tStructArray {key}\n\t\t\t\t{{\n\t\t\t\t\tArrayQBKey\n\t\t\t\t\t[\n'
                + ''.join(f'\t\t\t\t\t\t{t}\n' for t in names) + '\t\t\t\t\t]\n\t\t\t\t}\n')
    out += f'\t\t\t\tStructQBKey c5e00a8d = {NOTE_TEX[len(NOTE_TEX) // 2]}\n'
    out += '\t\t\t\tStructQBKey f6faf84b = WoR_HUD_blank\n'
    out += f'\t\t\t\tStructQBKey a53e0834 = {SPK_SRC_TEX}\n'   # 2.01: spoken notes (the plugin draws WoR bumps)
    return out


def _qb_rgba(c):
    return ':a{' + ''.join(f'%i({v})' for v in c) + ':a}'


PHRASE_LIST = 'WoR_HUD_phrase_qualities'
PHRASE_FX = 'vocals_end_phrase_NO_fx'


def phrase_qualities(vocals_text):
    """2.04 (user 2026-11-10 on run 135230 t144, mock_phrase_end_v1 approved): no phrase-end burst. The DE's grade list
    for HUD themes (ad5f7542, scripts/guitar/vocals.qb; every theme row names it in field 0x2b2e42e6) gives AVERAGE /
    SOLID / EXCELLENT vocals_end_phrase_GOOD_comet_fx (streaks + a spark burst in the grade's colour: EXCELLENT a green
    blob on the now line) and SLOPPY / ROUGH the BAD one (red sparks). WoR's own list has vocals_end_phrase_NO_fx on
    every grade. Ours: the DE list under our name with NO_fx on every row; texts, colours, health and scoring as the DE.
    vocals_score_percent_to_text reads the theme row's list (build.py points our row at this one)."""
    import re
    i = vocals_text.index('SectionArray ad5f7542')
    j = vocals_text.index('{', i)
    depth = 0
    for k in range(j, len(vocals_text)):
        depth += {'{': 1, '}': -1}.get(vocals_text[k], 0)
        if depth == 0:
            break
    de = vocals_text[i:k + 1]
    out, n = re.subn(r'StructQBKey fx_script = \S+', f'StructQBKey fx_script = {PHRASE_FX}', de)
    assert n == de.count('StructHeader') == 6, n
    return out.replace('SectionArray ad5f7542', f'SectionArray {PHRASE_LIST}', 1)


def global_sections(fx_text):
    """QB globals: the DE's comet particle table redefined under its own name with the "miss" sparks invisible (mock
    v3: the purple ball when not singing; every HUD theme: copying a replacement in by script with change ~ crashed
    vocals_create_highway, 2026-10-27), and our star power flag for the plugin."""
    import re
    src = fx_text[fx_text.index('SectionStruct vocals_comet_particle_effects'):]
    depth, end = 0, None
    for k, ch in enumerate(src):
        depth += {'{': 1, '}': -1}.get(ch, 0)
        if ch == '}' and depth == 0:
            end = k + 1
            break
    de = src[:end]
    # every "miss" struct: start colour alpha 0
    wor = re.sub(r'(StructStruct miss\s*\{\s*StructHeader\s*\{\s*StructArray start_color\s*\{\s*ArrayInteger\s*\[\s*\d+\s+\d+\s+\d+\s+)\d+',
                 r'\g<1>0', de)
    assert wor.count('StructStruct miss') == de.count('StructStruct miss') == 2 and wor != de
    # the singing sparks (orange Spark01 at 1.6 / 1.5: a big fireball, user 2026-10-27): WoR draws only a small yellow
    # flare along the sung note
    n_base = 0

    def base(m):
        nonlocal n_base
        n_base += 1
        (s0, e0) = COMET_SPARK_RGBA
        # the QB text takes one array value per line (2026-11-04: "255 200 60 255" on one line compiled to [0])
        def arr(c):
            return '\n' + ''.join(f'\t\t\t\t\t\t\t{v}\n' for v in c) + '\t\t\t\t\t\t'
        blk = re.sub(r'(StructArray start_color\s*\{\s*ArrayInteger\s*\[)[^\]]*(\])', lambda mm: mm.group(1) + arr(s0) + mm.group(2), m.group(0), count=1)
        blk = re.sub(r'(StructArray end_color\s*\{\s*ArrayInteger\s*\[)[^\]]*(\])', lambda mm: mm.group(1) + arr(e0) + mm.group(2), blk, count=1)
        blk = re.sub(r'(StructFloatX2 start_scale\s*\{\s*Floats \[)[^\]]*(\])', rf'\g<1>{COMET_SPARK[0]:.5f}, {COMET_SPARK[0]:.5f}\g<2>', blk, count=1)
        blk = re.sub(r'(StructFloatX2 end_scale\s*\{\s*Floats \[)[^\]]*(\])', rf'\g<1>{COMET_SPARK[1]:.5f}, {COMET_SPARK[1]:.5f}\g<2>', blk, count=1)
        blk, nv = re.subn(r'StructFloat velocity = [-\d.]+', 'StructFloat velocity = 0.00', blk, count=1)
        blk, nt = re.subn(r'StructFloat time = [-\d.]+', f'StructFloat time = {COMET_SPARK_TIME:.2f}', blk, count=1)
        assert nv == nt == 1, (nv, nt)
        return blk
    # each base block from its material to its time (the last field)
    wor = re.sub(r'StructQBKey material = sys_Particle_Spark01_sys_Particle_Spark01\s*StructArray start_color\s*\{\s*ArrayInteger\s*\[\s*255\s+128\s+0\s+255\s*\]\s*\}'
                 r'(?:(?!StructQBKey material).)*?StructFloat time = [-\d.]+', base, wor, flags=re.S)
    assert n_base == 2, n_base
    # star power (scrolling_sp / static_sp): the cyan sparks (128,255,255 at 1.5 / 0.5, a trail) as small as the
    # singing ones and without the trail, in their own colours; the star on our Star03 material
    n_sp = 0

    def sp_spark(m):
        nonlocal n_sp
        n_sp += 1
        blk = re.sub(r'(StructFloatX2 start_scale\s*\{\s*Floats \[)[^\]]*(\])', rf'\g<1>{SP_SPARK[0]:.5f}, {SP_SPARK[0]:.5f}\g<2>', m.group(0), count=1)
        blk = re.sub(r'(StructFloatX2 end_scale\s*\{\s*Floats \[)[^\]]*(\])', rf'\g<1>{SP_SPARK[1]:.5f}, {SP_SPARK[1]:.5f}\g<2>', blk, count=1)
        blk, nv = re.subn(r'StructFloat velocity = [-\d.]+', 'StructFloat velocity = 0.00', blk, count=1)
        blk, nt = re.subn(r'StructFloat time = [-\d.]+', f'StructFloat time = {COMET_SPARK_TIME:.2f}', blk, count=1)
        assert nv == nt == 1, (nv, nt)
        # 2.10 (user 2026-11-11: "the fireball should be hidden when the star is there"): in star power the star alone,
        # these sparks (the white-hot ball in its middle) invisible: start and end colour alpha 0
        blk, na = re.subn(r'(StructArray (?:start|end)_color\s*\{\s*ArrayInteger\s*\[\s*\d+\s+\d+\s+\d+\s+)\d+', r'\g<1>0', blk)
        assert na == 2, na
        return blk
    wor = re.sub(r'StructQBKey material = sys_Particle_Spark01_sys_Particle_Spark01\s*StructArray start_color\s*\{\s*ArrayInteger\s*\[\s*128\s+255\s+255\s+255\s*\]\s*\}'
                 r'(?:(?!StructQBKey material).)*?StructFloat time = [-\d.]+', sp_spark, wor, flags=re.S)
    assert n_sp == 2, n_sp
    wor, n_star = re.subn(r'StructQBKey material = sys_Particle_Star01_sys_Particle_Star01\b', f'StructQBKey material = {STAR_MAT}', wor)
    assert n_star == 2, n_star
    # 2.04: the star bigger (STAR_SCALE: its start scale; it shrinks to 0)
    wor, n_ss = re.subn(r'(StructQBKey material = ' + STAR_MAT + r'(?:(?!StructQBKey material).)*?StructFloatX2 start_scale\s*\{\s*Floats \[)[^\]]*(\])',
                        lambda m: f'{m.group(1)}{STAR_SCALE:.5f}, {STAR_SCALE:.5f}{m.group(2)}', wor, flags=re.S)
    assert n_ss == 2, n_ss
    # 2.05 (user 2026-11-10: "THE SINGLE STAR (we currently have 3)"; mock_minor_v1 E approved): the DE's emitter makes a
    # star every 0.05 s living 1 s, shrinking and fading, so several copies overlap. One at a time: a new star every
    # STAR_LIFE s living as long, at its full size and colour all its life, not drifting
    n_one = 0

    def one_star(m):
        nonlocal n_one
        n_one += 1
        blk = m.group(0)
        # 2.09: WoR's bluer colour, one fixed spin from a fixed angle (mock_star_v1)
        col = re.search(r'StructArray start_color\s*\{\s*ArrayInteger\s*\[([^\]]*)\]', blk).group(1)
        nums = iter(STAR_RGB + (0,))                 # 2.10: invisible (the sprite WoR_sp_star draws the star)
        col = re.sub(r'\d+', lambda _: str(next(nums)), col)
        blk, f = re.subn(r'(StructArray start_color\s*\{\s*ArrayInteger\s*\[)[^\]]*(\])', lambda mm: mm.group(1) + col + mm.group(2), blk, count=1)
        blk, g = re.subn(r'StructFloat start_angle_spread = [-\d.]+', 'StructFloat start_angle_spread = 0.00', blk, count=1)
        # min / max_rotation: one random angle per particle (no spin: run band-20261111-023428's video): 0
        blk, h = re.subn(r'StructFloat min_rotation = [-\d.]+', 'StructFloat min_rotation = 0.00', blk, count=1)
        blk, i = re.subn(r'StructFloat max_rotation = [-\d.]+', 'StructFloat max_rotation = 0.00', blk, count=1)
        assert f == g == h == i == 1, (f, g, h, i)
        blk, a = re.subn(r'(StructArray end_color\s*\{\s*ArrayInteger\s*\[)[^\]]*(\])', lambda mm: mm.group(1) + col + mm.group(2), blk, count=1)
        blk, b = re.subn(r'(StructFloatX2 end_scale\s*\{\s*Floats \[)[^\]]*(\])', lambda mm: f'{mm.group(1)}{STAR_SCALE:.5f}, {STAR_SCALE:.5f}{mm.group(2)}', blk, count=1)
        blk, c = re.subn(r'StructFloat emit_rate = [-\d.]+', f'StructFloat emit_rate = {STAR_LIFE:.2f}', blk, count=1)
        blk, d = re.subn(r'StructFloat velocity = [-\d.]+', 'StructFloat velocity = 0.00', blk, count=1)
        blk, e = re.subn(r'StructFloat time = [-\d.]+', f'StructFloat time = {STAR_LIFE:.2f}', blk, count=1)
        assert a == b == c == d == e == 1, (a, b, c, d, e)
        return blk
    wor = re.sub(r'StructQBKey material = ' + STAR_MAT + r'(?:(?!StructQBKey material).)*?StructFloat time = [-\d.]+', one_star, wor, flags=re.S)
    assert n_one == 2, n_one
    # the flying streaks around it (the DE's VH_SP_FX01 emitters, 2 per star power table): invisible (none in WoR)
    n_fx = 0

    def no_streak(m):
        nonlocal n_fx
        n_fx += 1
        blk, k = re.subn(r'(StructArray (?:start|end)_color\s*\{\s*ArrayInteger\s*\[\s*\d+\s+\d+\s+\d+\s+)\d+', r'\g<1>0', m.group(0))
        assert k == 2, k
        return blk
    wor = re.sub(r'StructQBKey material = VH_SP_FX01\s*StructArray start_color(?:(?!StructQBKey material).)*?StructArray end_color\s*\{[^}]*\}',
                 no_streak, wor, flags=re.S)
    assert n_fx == 4, n_fx
    return '\n'.join([wor, 'SectionInteger WoR_HUD_vocal_sp 0\n', 'SectionInteger WoR_HUD_get_ready 0\n',
                      'SectionInteger WoR_HUD_phrase_start 0\n', 'SectionInteger WoR_HUD_phrase_end 0\n',
                      'SectionInteger WoR_HUD_phrase_ms 0\n',
                      'SectionInteger WoR_HUD_karaoke 0\n', 'SectionInteger WoR_HUD_karaoke_test 0\n'])

def _globals_body(ours):
    if os.environ.get('WOR_NO_VGLOBALS'):          # bisect switch (2026-10-27 crash at vocals_create_highway)
        return ''
    scale = LYRIC_SCALE if ours else LYRIC_SCALE_DE
    col = LYRIC_RGBA if ours else LYRIC_RGBA_DE
    tag = 'wor' if ours else 'de'
    return (f'\t\t:i $change$$vocal_lyric_font_scale$ = %vec2({scale[0]},{scale[1]})\n'
            f'\t\t:i $change$$vocal_scrolling_lyric_rgba$ = {_qb_rgba(col["upcoming"])}\n'
            f'\t\t:i $change$$vocal_scrolling_word_highlight$ = {_qb_rgba(col["current"])}\n'
            f'\t\t:i $change$$vocal_scrolling_lyric_after$ = {_qb_rgba(col["sung"])}\n'
            # 1.89 (user 2026-11-06: no line behind the now line, the sung parts of the notes FILLED as in WoR): the
            # DE's sprite paint (read per highway at its creation, 0x4711f0) instead of the Waveform_UI trace; the
            # segments are ours (WoR_HUD_vocal_create_paint)
            f'\t\t:i $change$$vocal_enable_material_paint$ = %i({0 if ours else 1})\n'
            )   # NOT changed: vocal_gem_colors / vocals_comet_particle_effects (copying them with ~ crashed vocals_create_highway, 2026-10-27)


# The DE's vocal globals switched with the theme: the DE's per-theme vocal setup 0x74586fa3 (notes, lyric font) is
# wrapped (plugin 1.58 swap), and setup_hud runs the same at every song (tools/wor_battle.py's wrapper).
SCRIPTS = (
    'Script WoR_HUD_vocals_globals [\n'
    '\t:i if $[4c1beb8d]$$value$ = $WoR_HUD_sp_highway$\n'
    + _globals_body(True) +
    '\t:i else \n'
    + _globals_body(False) +
    '\t:i endif\n'
    '\t:i $change$$WoR_HUD_vocal_sp$ = %i(0)\n'
    '\t:i endfunction\n]\n\n'
    'Script WoR_HUD_vocal_note_setup [\n'
    '\t:i $WoR_HUD_vocal_note_setup_orig$ isNull\n'
    '\t:i $WoR_HUD_vocals_globals$ isNull\n'
    '\t:i endfunction\n]\n\n'
    # 4-player band (hud_3g1v, user 2026-10-27 recording): the vocalist's health meter (our BAND_top_meter instance)
    # never shows, while the same panel in hud_1g1v does; what hides it isn't found in the DE scripts yet. A second after
    # setup, a vocalist's meter that is hidden is shown and the DE's health widget attached to it (as guitar_hud does);
    # its state is logged either way.
    'Script WoR_HUD_vocal_health_start [\n'
    '\t:i if $[4c1beb8d]$$value$ = $WoR_HUD_sp_highway$\n'
    '\t\t:i $KillSpawnedScript$$id$ = $WoR_HUD_vocal_health$\n'
    '\t\t:i $spawnscriptnow$$WoR_HUD_vocal_health$$id$ = $WoR_HUD_vocal_health$\n'
    '\t\t:i $KillSpawnedScript$$id$ = $WoR_HUD_vocal_get_ready$\n'
    '\t\t:i $spawnscriptnow$$WoR_HUD_vocal_get_ready$$id$ = $WoR_HUD_vocal_get_ready$\n'
    '\t\t:i $KillSpawnedScript$$id$ = $WoR_HUD_vocal_phrase_watch$\n'
    '\t\t:i $spawnscriptnow$$WoR_HUD_vocal_phrase_watch$$id$ = $WoR_HUD_vocal_phrase_watch$\n'
    '\t\t:i $KillSpawnedScript$$id$ = $WoR_HUD_karaoke_start$\n'                     # 2.13 karaoke (karaoke_scripts)
    '\t\t:i $spawnscriptnow$$WoR_HUD_karaoke_start$$id$ = $WoR_HUD_karaoke_start$\n'
    '\t:i endif\n'
    '\t:i endfunction\n]\n\n'
    # the phrase box over the whole phrase (user 2026-11-07: "the precision bar needs to be the sum of all notes in the
    # phrase, currently you're doing precision per word"): the song's <prefix>_vocals_phrases (time, flag pairs: the
    # phrase boundaries, ms) gives the current phrase; its notes' total length comes from <prefix>_song_vocals (time,
    # length, pitch), scanned 16 notes a frame from a running pointer (sorted arrays). The plugin reads
    # WoR_HUD_phrase_start / _end / _ms (0 until the scan is done). Stops when the song's arrays are gone.
    'Script WoR_HUD_vocal_phrase_watch [\n'
    '\t:i $change$$WoR_HUD_phrase_start$ = %i(0)\n'
    '\t:i $change$$WoR_HUD_phrase_end$ = %i(0)\n'
    '\t:i $change$$WoR_HUD_phrase_ms$ = %i(0)\n'
    '\t:i $get_song_prefix$$song$ = (~$current_song$)\n'
    '\t:i $FormatText$$checksumname$ = $WoR_notes$%s("%s_song_vocals")$s$ = %GLOBAL%$song_prefix$$addtostringlookup$\n'
    '\t:i $FormatText$$checksumname$ = $WoR_phr$%s("%s_vocals_phrases")$s$ = %GLOBAL%$song_prefix$$addtostringlookup$\n'
    '\t:i if NOT $GlobalExists$$name$ = %GLOBAL%$WoR_notes$$type$ = $array$\n'
    '\t\t:i return\n'
    '\t:i endif\n'
    '\t:i if NOT $GlobalExists$$name$ = %GLOBAL%$WoR_phr$$type$ = $array$\n'
    '\t\t:i return\n'
    '\t:i endif\n'
    '\t:i $GetArraySize$~%GLOBAL%$WoR_notes$\n'
    '\t:i $WoR_nsize$ = %GLOBAL%$array_size$\n'
    '\t:i $printf$%s("WoR_HUD: phrase watch on")\n'
    '\t:i $GetArraySize$~%GLOBAL%$WoR_phr$\n'
    '\t:i $WoR_psize$ = %GLOBAL%$array_size$\n'
    '\t:i if (%GLOBAL%$WoR_psize$ < %i(2))\n'
    '\t\t:i return\n'
    '\t:i endif\n'
    '\t:i $WoR_pi$ = %i(0)\n'
    '\t:i $WoR_nj$ = %i(0)\n'
    '\t:i $WoR_ms$ = %i(0)\n'
    '\t:i $WoR_done$ = %i(0)\n'
    '\t:i $WoR_start$ = (~%GLOBAL%$WoR_phr$:a{%i(0):a})\n'
    '\t:i $WoR_end$ = %i(999999999)\n'
    '\t:i if (%GLOBAL%$WoR_psize$ > %i(2))\n'
    '\t\t:i $WoR_end$ = (~%GLOBAL%$WoR_phr$:a{%i(2):a})\n'
    '\t:i endif\n'
    '\t:i $change$$WoR_HUD_phrase_start$ = %GLOBAL%$WoR_start$\n'
    '\t:i $change$$WoR_HUD_phrase_end$ = %GLOBAL%$WoR_end$\n'
    '\t:i while \n'
    '\t\t:i if NOT $GlobalExists$$name$ = %GLOBAL%$WoR_notes$$type$ = $array$\n'
    '\t\t\t:i return\n'
    '\t\t:i endif\n'
    '\t\t:i if NOT $GlobalExists$$name$ = %GLOBAL%$WoR_phr$$type$ = $array$\n'
    '\t\t\t:i return\n'
    '\t\t:i endif\n'
    '\t\t:i $getsongtimems$\n'
    # the next phrase (one step a frame: catches up within a few frames after a skipped lead-in)
    '\t\t:i $WoR_pn$ = (%GLOBAL%$WoR_pi$ + %i(2))\n'
    '\t\t:i if (%GLOBAL%$WoR_pn$ < %GLOBAL%$WoR_psize$)\n'
    '\t\t\t:i if (%GLOBAL%$time$ >= (~%GLOBAL%$WoR_phr$:a{%GLOBAL%$WoR_pn$:a}))\n'
    '\t\t\t\t:i $WoR_pi$ = %GLOBAL%$WoR_pn$\n'
    '\t\t\t\t:i $WoR_start$ = (~%GLOBAL%$WoR_phr$:a{%GLOBAL%$WoR_pi$:a})\n'
    '\t\t\t\t:i $WoR_end$ = %i(999999999)\n'
    '\t\t\t\t:i $WoR_pn$ = (%GLOBAL%$WoR_pi$ + %i(2))\n'
    '\t\t\t\t:i if (%GLOBAL%$WoR_pn$ < %GLOBAL%$WoR_psize$)\n'
    '\t\t\t\t\t:i $WoR_end$ = (~%GLOBAL%$WoR_phr$:a{%GLOBAL%$WoR_pn$:a})\n'
    '\t\t\t\t:i endif\n'
    '\t\t\t\t:i $WoR_ms$ = %i(0)\n'
    '\t\t\t\t:i $WoR_done$ = %i(0)\n'
    '\t\t\t\t:i $change$$WoR_HUD_phrase_ms$ = %i(0)\n'
    '\t\t\t\t:i $change$$WoR_HUD_phrase_start$ = %GLOBAL%$WoR_start$\n'
    '\t\t\t\t:i $change$$WoR_HUD_phrase_end$ = %GLOBAL%$WoR_end$\n'
    '\t\t\t:i endif\n'
    '\t\t:i endif\n'
    # the phrase's notes: up to 16 a frame from the running pointer
    '\t\t:i if (%GLOBAL%$WoR_done$ = %i(0))\n'
    '\t\t\t:i while \n'
    '\t\t\t\t:i if (%GLOBAL%$WoR_done$ = %i(0))\n'
    '\t\t\t\t\t:i if (%GLOBAL%$WoR_nj$ < %GLOBAL%$WoR_nsize$)\n'
    '\t\t\t\t\t\t:i $WoR_nt$ = (~%GLOBAL%$WoR_notes$:a{%GLOBAL%$WoR_nj$:a})\n'
    '\t\t\t\t\t\t:i if (%GLOBAL%$WoR_nt$ < %GLOBAL%$WoR_end$)\n'
    '\t\t\t\t\t\t\t:i if (%GLOBAL%$WoR_nt$ >= %GLOBAL%$WoR_start$)\n'
    '\t\t\t\t\t\t\t\t:i $WoR_nl$ = (%GLOBAL%$WoR_nj$ + %i(1))\n'
    '\t\t\t\t\t\t\t\t:i $WoR_ms$ = (%GLOBAL%$WoR_ms$ + (~%GLOBAL%$WoR_notes$:a{%GLOBAL%$WoR_nl$:a}))\n'
    '\t\t\t\t\t\t\t:i endif\n'
    '\t\t\t\t\t\t\t:i $WoR_nj$ = (%GLOBAL%$WoR_nj$ + %i(3))\n'
    '\t\t\t\t\t\t:i else \n'
    '\t\t\t\t\t\t\t:i $WoR_done$ = %i(1)\n'
    '\t\t\t\t\t\t:i endif\n'
    '\t\t\t\t\t:i else \n'
    '\t\t\t\t\t\t:i $WoR_done$ = %i(1)\n'
    '\t\t\t\t\t:i endif\n'
    '\t\t\t\t:i endif\n'
    '\t\t\t:i loop_to %i(16)\n'
    '\t\t\t:i if (%GLOBAL%$WoR_done$ = %i(1))\n'
    '\t\t\t\t:i $change$$WoR_HUD_phrase_ms$ = %GLOBAL%$WoR_ms$\n'
    '\t\t\t:i endif\n'
    '\t\t:i endif\n'
    '\t\t:i $wait$%i(1)$gameframe$\n'
    '\t:i loop_to %i(216000)\n'
    '\t:i endfunction\n]\n\n'
    # WoR's "Get Ready!" (user 2026-11-06: it appears abruptly 5 s before the first vocal note and stays 3 s, centred
    # on the vocal highway): the song's <prefix>_song_vocals array (time, length, pitch per note, ms) gives the first
    # note; one wait to GET_READY_LEAD before it, the text on every vocalist's highway, GET_READY_SHOW later off again
    'Script WoR_HUD_vocal_get_ready [\n'
    '\t:i $wait$%f(0.5)$seconds$\n'
    '\t:i $get_song_prefix$$song$ = (~$current_song$)\n'
    '\t:i $FormatText$$checksumname$ = $WoR_notes$%s("%s_song_vocals")$s$ = %GLOBAL%$song_prefix$$addtostringlookup$\n'
    '\t:i if NOT $GlobalExists$$name$ = %GLOBAL%$WoR_notes$$type$ = $array$\n'
    '\t\t:i $printf$%s("WoR_HUD: get ready: no %s")$s$ = %GLOBAL%$WoR_notes$\n'
    '\t\t:i return\n'
    '\t:i endif\n'
    '\t:i $GetArraySize$~%GLOBAL%$WoR_notes$\n'
    '\t:i if (%GLOBAL%$array_size$ < %i(1))\n'
    '\t\t:i return\n'
    '\t:i endif\n'
    # (1.90's single wait from the song time at the start was off: AutoLaunch skips the lead-in) the song time is
    # polled every frame, up to 10 minutes; at the mark the plugin shows the sprite while WoR_HUD_get_ready is 1
    f'\t:i $WoR_mark$ = ((~%GLOBAL%$WoR_notes$:a{{%i(0):a}}) - %i({GET_READY_LEAD}))\n'
    '\t:i $printf$%s("WoR_HUD: get ready at song time %m ms, first vocal note %n ms")$m$ = %GLOBAL%$WoR_mark$'
    '$n$ = (~%GLOBAL%$WoR_notes$:a{%i(0):a})\n'
    '\t:i while \n'
    '\t\t:i $getsongtimems$\n'
    '\t\t:i if (%GLOBAL%$time$ >= %GLOBAL%$WoR_mark$)\n'
    '\t\t\t:i $printf$%s("WoR_HUD: get ready shown at song time %t ms")$t$ = %GLOBAL%$time$\n'
    '\t\t\t:i $change$$WoR_HUD_get_ready$ = %i(1)\n'
    f'\t\t\t:i $wait$%f({GET_READY_SHOW / 1000:.1f})$seconds$\n'
    '\t\t\t:i $change$$WoR_HUD_get_ready$ = %i(0)\n'
    '\t\t\t:i return\n'
    '\t\t:i endif\n'
    '\t\t:i $wait$%i(1)$gameframe$\n'
    '\t:i loop_to %i(36000)\n'
    '\t:i endfunction\n]\n\n'
    'Script WoR_HUD_vocal_health [\n'
    '\t:i $wait$%f(1.0)$seconds$\n'
    '\t:i $GameMode_GetNumPlayersShown$\n'
    '\t:i $p$ = %i(1)\n'
    '\t:i while \n'
    '\t\t:i $getplayerinfo$%GLOBAL%$p$$part$\n'
    '\t\t:i if (%GLOBAL%$part$ = $Vocals$)\n'
    '\t\t\t:i $getplayerinfo$%GLOBAL%$p$$hud_parent$\n'
    '\t\t\t:i if $ScreenElementExists$$id$ = $hud_root$\n'
    '\t\t\t\t:i if $hud_root$.$desc_resolvealias$$name$ = %GLOBAL%$hud_parent$$param$ = $parent_id$\n'
    '\t\t\t\t\t:i if $ScreenElementExists$$id$ = :s{%GLOBAL%$parent_id$$child$ = $BAND_top_meter$:s}\n'
    '\t\t\t\t\t\t:i $ResolveScreenElementID$$id$ = :s{%GLOBAL%$parent_id$$child$ = $BAND_top_meter$:s}$param$ = $meter_id$\n'
    '\t\t\t\t\t\t:i $GetScreenElementProps$$id$ = %GLOBAL%$meter_id$\n'
    '\t\t\t\t\t\t:i $printf$%s("WoR_HUD: vocal health meter p%p alpha %a")$p$ = %GLOBAL%$p$$a$ = %GLOBAL%$alpha$\n'
    '\t\t\t\t\t\t:i if (%GLOBAL%$alpha$ < %f(0.5))\n'
    '\t\t\t\t\t\t\t:i $SetScreenElementProps$$id$ = %GLOBAL%$meter_id$$alpha$ = %i(1)\n'
    '\t\t\t\t\t\t\t:i $HUD_attach_widget_player_health$$Vocals$ = %i(1)$parent_id$ = :s{%GLOBAL%$parent_id$$child$ = $BAND_top_meter$:s}$player$ = %GLOBAL%$p$\n'
    '\t\t\t\t\t\t:i endif\n'
    '\t\t\t\t\t:i else \n'
    '\t\t\t\t\t\t:i $printf$%s("WoR_HUD: vocal health meter p%p: no BAND_top_meter")$p$ = %GLOBAL%$p$\n'
    '\t\t\t\t\t:i endif\n'
    '\t\t\t\t:i endif\n'
    '\t\t\t:i endif\n'
    '\t\t:i endif\n'
    '\t\t:i %GLOBAL%$p$ = (%GLOBAL%$p$ + %i(1))\n'
    '\t:i loop_to %GLOBAL%$num_players_shown$\n'
    '\t:i endfunction\n]\n\n'
    'Script WoR_HUD_vocal_note_setup_orig [\n'
    '\t:i $printf$%s("WoR_HUD: vocal note setup placeholder ran, plugin swap missing")\n'
    '\t:i endfunction\n]\n')


def _v2(x, y):
    return f'%vec2({x:.4f},{y:.4f})'


def grade_scripts():
    """Phrase end (plugin swap of the DE's ddb4a0e3, which runs with quality 0..1 and player at every phrase end):
    the DE's own body still runs (its message is hidden by our vocals_message swap, its comet / border flash stay),
    then with our theme WoR's grade flip in the vocalist's panel (props of wor_vocal_mult_ghwor)."""
    wait = '\t\t:i $wait$%i(1)$gameframe$\n'
    fold = [1.0 - (k + 1) / FLIP_STEPS for k in range(FLIP_STEPS)]           # 5/6 .. 0
    grow = [(k + 1) / FLIP_STEPS for k in range(FLIP_STEPS)]                 # 1/6 .. 1
    set_ = '\t\t:i %GLOBAL%$meter_id$.$se_setprops$'
    out = ('Script WoR_HUD_vocal_phrase_end [\n'
           '\t:i $WoR_HUD_vocal_phrase_end_orig$ isNull\n'
           '\t:i if $[4c1beb8d]$$value$ = $WoR_HUD_sp_highway$\n'
           '\t\t:i if NOT $GotParam$$quality$\n'
           '\t\t\t:i $quality$ = %f(1.0)\n'
           '\t\t:i endif\n'
           '\t\t:i $KillSpawnedScript$$id$ = $WoR_HUD_vocal_grade$\n'
           '\t\t:i $spawnscriptnow$$WoR_HUD_vocal_grade$$id$ = $WoR_HUD_vocal_grade$'
           '$params$ = :s{$player$ = %GLOBAL%$player$$quality$ = %GLOBAL%$quality$:s}\n'
           '\t:i endif\n'
           '\t:i endfunction\n]\n\n'
           'Script WoR_HUD_vocal_phrase_end_orig [\n'
           '\t:i $printf$%s("WoR_HUD: vocal phrase end placeholder ran, plugin swap missing")\n'
           '\t:i endfunction\n]\n\n'
           # the vocalist's panel: player_meter of the player's v1 container (as WoR_HUD_vocal_health finds it)
           'Script WoR_HUD_vocal_grade [\n'
           '\t:i $getplayerinfo$%GLOBAL%$player$$hud_parent$\n'
           '\t:i if $ScreenElementExists$$id$ = $hud_root$\n'
           '\t\t:i if $hud_root$.$desc_resolvealias$$name$ = %GLOBAL%$hud_parent$$param$ = $parent_id$\n'
           '\t\t\t:i if $ScreenElementExists$$id$ = :s{%GLOBAL%$parent_id$$child$ = $player_meter$:s}\n'
           '\t\t\t\t:i $ResolveScreenElementID$$id$ = :s{%GLOBAL%$parent_id$$child$ = $player_meter$:s}$param$ = $meter_id$\n'
           '\t\t\t\t:i $WoR_HUD_vocal_grade_flip$$meter_id$ = %GLOBAL%$meter_id$$quality$ = %GLOBAL%$quality$\n'
           '\t\t\t:i endif\n'
           '\t\t:i endif\n'
           '\t:i endif\n'
           '\t:i endfunction\n]\n\n'
           'Script WoR_HUD_vocal_grade_flip [\n'
           '\t:i $q$ = %GLOBAL%$quality$\n'
           '\t:i if (%GLOBAL%$q$ < %f(0.0))\n\t\t:i $q$ = %f(0.0)\n\t:i endif\n'
           '\t:i if (%GLOBAL%$q$ > %f(1.0))\n\t\t:i $q$ = %f(1.0)\n\t:i endif\n'
           '\t:i $WoR_i$ = %i(0)\n')
    for i, m in enumerate(GRADE_MIN[1:], 1):
        out += f'\t:i if (%GLOBAL%$q$ >= %f({m:.2f}))\n\t\t:i $WoR_i$ = %i({i})\n\t:i endif\n'
    out += ('\t:i $WoR_grades$ = :a{' + ''.join(f'${t}$' for t in GRADE_TEX) + ':a}\n'
            '\t:i $WoR_tex$ = (%GLOBAL%$WoR_grades$:a{%GLOBAL%$WoR_i$:a})\n')
    out += '\t:i if $ScreenElementExists$$id$ = %GLOBAL%$meter_id$\n'
    # 1. the multiplier and the phrase box fold away (the fill folds with the box; its level is the plugin's)
    for s in fold:
        out += (f'{set_}$WoR_nixie_scale$ = {_v2(1, s)}$WoR_pp_tube_scale$ = {_v2(1, s)}'
                f'$WoR_pp_fill_scale$ = {_v2(0, s)}\n{wait}')
    # 2. the grade word unfolds, holds 0.4 s, folds
    out += f'{set_}$WoR_word_texture$ = %GLOBAL%$WoR_tex$$WoR_word_alpha$ = %f(1.0)\n'
    for s in grow:
        out += f'{set_}$WoR_word_scale$ = {_v2(1, s)}\n{wait}'
    out += '\t\t:i $wait$%f(0.4)$seconds$\n'
    for s in fold:
        out += f'{set_}$WoR_word_scale$ = {_v2(1, s)}\n{wait}'
    out += f'{set_}$WoR_word_alpha$ = %f(0.0)\n'
    # 3. the meters unfold; the box starts empty and fills live through the next phrase (WoR)
    for s in grow:
        out += (f'{set_}$WoR_nixie_scale$ = {_v2(1, s)}$WoR_pp_tube_scale$ = {_v2(1, s)}'
                f'$WoR_pp_fill_scale$ = {_v2(0, s)}\n')
        if s < 1.0:
            out += wait
    out += '\t:i endif\n\t:i endfunction\n]\n'
    return out


# The pitch trace (the DE's ekgelement, a Waveform_UI material made by vocals_setup_paint_material): the DE paints it
# orange (user 2026-11-04: "an orange trail behind the green plasma line"); WoR's same script and its star power
# on / off set yellow (cyan in star power), which fills the sung parts of the notes. m_psColors0..7 (x, y, z, w), from
# WoR's vocals_highway_fx (setup = star power off).
PAINT_WOR = {
    'off': [(0.99, 0.91, 0.21, 0.0), (0.99, 0.99, 0.26, 1.5), (1.0, 0.75, 0.12, 0.0), (0.0, 0.0, 0.0, 0.0),
            (2.0, 1.0, 0.0, 0.0), (0.0, 0.0, 0.1, 0.0), (1.0, 0.6, 0.2, 0.0), (1.0, 1.0, 0.3, 0.0)],
    'on': [(0.26, 1.0, 0.99, 0.0), (0.26, 1.0, 0.99, 1.0), (0.12, 0.75, 1.0, 0.0), (0.0, 0.0, 0.0, 0.0),
           (0.0, 1.4, 1.4, 0.0), (0.0, 0.0, 0.1, 0.0), (0.2, 0.6, 1.0, 0.0), (0.3, 1.0, 1.0, 0.0)],
}
# the plugin swaps (kScriptSwaps): DE script -> ours; the DE body moves to the _orig placeholder
# sung-note fill (sprite paint, WoR_HUD_vocal_create_paint): texture, height in the note container (notes 15 tall with
# 3-unit outlines), WoR's yellow / star power cyan
PAINT_TEX = 'WoR_HUD_vpaint'
# 2.08 (user 2026-11-10: "you still didn't add the blur to the trailing already past portions of notes (including past
# notes as well)"; mock_vocal_cal_v1 C approved): the fill is soft on all four edges, a box of the stretch blurred
# FILL_BLUR units (sigma; WoR's past fills rise 10-90 % over ~4 units), so its texture holds the ends: one per length
# band (FILL_BANDS lower edges; the plugin picks by the stretch's length and lays the sprite FILL_PAD wider each side)
FILL_BLUR = 1.5
FILL_PAD = 3.0 * FILL_BLUR
# 2.14 (user 2026-12-02 on run 001532: "when the note is filled it needs to be seemlessly ... it looks like a glowing
# border with a yellow slightly different where it should be the same, also it should have no glow on the sides, only on
# top and bottom"; then "no borders, it needs to perfectly blend in, really just fill the fuckin thing";
# docs/mocks/mock_sung_fill_v1.png): the 2.08 fill sat inside the 2.07 rectangle, ~2 units short of the 2.12 outline on
# every side, soft on all four edges, so the outline's walls showed round it as a dimmer ring. Now the sung stretch is
# one opaque block over the outline's whole box (note_outer: the walls' outer half-brightness edges up and down, their
# FILL_END_TH edge along the note), hard ends, and a soft top / bottom only: FILL_EDGE (sigma, anti-aliasing) plus a
# glow FILL_GLOW sigma at FILL_GLOW_GAIN (WoR: ~2-3 px of glow above and below the sung bar at 720p). The sprite spans
# the stretch exactly along x and FILL_PAD more above and below.
FILL_EDGE, FILL_GLOW, FILL_GLOW_GAIN = 0.4, 1.6, 0.55
# 2.17 (mock_sung_bar_v1, approved "17 -> 14"): over 31 WoR band frames (every 2 s) the settled sung bar is as tall
# as its own unsung outline (FWHM - outline outer height +0.2 units); ours was +1.9 (16.45 vs 14.6, runs 110407 ..
# 131848): the glow at 0.55 sat above half the bar's brightness, so it widened the bar ~0.7 units each side. Below 0.5
# it stays a soft halo and the bar's FWHM is the outline's box. (The outline itself: ours 14.6, WoR's ~13.7; not
# changed here.)
FILL_GLOW_GAIN = 0.35
FILL_END_TH, FILL_SIDE_TH = 0.1, 0.4                  # of the walls' peak alpha
# 2.18 (mock_note_height_v1 row B, user "Build A + B"): the settled bar to its outline + 0.2 (WoR's relation; 2.17
# measured +0.76: 15.4 over 14.64). WoR's bar flank lies on its outline's; ours sat ~0.5 further out each side with a
# longer glow tail. The fill box at half the walls' peak (note_outer: 0.16 in each side on 2.16's walls) and a weaker
# glow. With 2.18's thinner walls (row A) two 1D models (bar_model, scratch; outline weight under the bar 1 / 0.5)
# predict bar - outline +0.04 / +0.50 at gain 0.30 and -0.10 / +0.38 at 0.25 (their spread ~0.45): 0.27 sits on +0.2
# between them. To be confirmed by a run's yel-metric measurement.
FILL_SIDE_TH, FILL_GLOW_GAIN = 0.5, 0.27
FILL_BANDS = [2 ** (i / 2) for i in range(19)]      # 1 .. 512 units
FILL_TEXS = [f'WoR_HUD_vfill_{i}' for i in range(len(FILL_BANDS))]
# the trail (WoR: the stretch just sung swells behind the now line, 23-28 units tall 8 units back, 22-24 at 30, 16-19
# at 60, the note's ~15 at 100, blurred): a sprite on each fill's right end, min(TRAIL_D, stretch) long, (1 + TRAIL_K
# (1 - d / TRAIL_D)) the fill's height d units back, blurred TRAIL_BLUR; fading out over TRAIL_FADE s once the stretch
# stops growing. One texture per length (TRAIL_LENS; the shape is cut at the stretch's start, not squeezed)
TRAIL_D, TRAIL_K, TRAIL_BLUR, TRAIL_FADE = 85.0, 0.75, 2.0, 0.25
TRAIL_PAD = 3.0 * TRAIL_BLUR
TRAIL_LENS = sorted({round(min(TRAIL_D, 2.0 * 2 ** (i / 4)), 3) for i in range(23)})
TRAIL_TEX = [f'WoR_HUD_vtrail_{i}' for i in range(len(TRAIL_LENS))]
UI_TEX += FILL_TEXS[1:]                              # set by the plugin by name (the theme pak is near its cap;
                                                     # the desc's own textures, [0] and the halo, stay in the theme pak)
# (2.16: the trail is replaced by the swell, SWELL_*; TRAIL_* / _trail_tex stay for tools/check_vocal_cal_208.py)
FILL_TEX, FILL_POOL = FILL_TEXS[0], 24          # 1.92: the plugin's own sung-note fill (sprites in note_scale)
PAINT_H = 11.0
# 1.94 (user 2026-11-07: "the filled boxes never can be outside the box, need to be the exact same color as the border
# and needs to be as tall as the rectangle itself so it touches the walls"): the fill is the outline's own colour (in
# star power too: the outlines stay yellow), solid, laid over the rectangle's inside (note_interior) and FILL_OVERLAP
# canvas units into each wall so no dark seam shows between the fill and the walls
PAINT_RGB, PAINT_SP_RGB = NOTE_RGB, (56, 255, 255)   # 2.08: WoR's SP sung fill 56,255,255 (2.07 (120, 255, 255))
FILL_OVERLAP = 0.75
# 2.05 (user 2026-11-10: "the notes are kind of blurred when they're played in WOR original"; mock_minor_v1 F): the
# fill covers the top and bottom walls and FILL_SPILL beyond them, its top and bottom edges soft (FILL_TEX fades over
# its outer FILL_SOFT units); the ends stay as before (FILL_OVERLAP into the end walls, hard)
FILL_SPILL, FILL_SOFT = 1.0, 1.4
FILL_OVERLAP_Y = 2.6 + FILL_SPILL                      # 2.07: 2.05's (its NOTE_EDGE_Y 2.6), the hit fill's height as 2.05
# 2.01 spoken notes (user 2026-11-10: "Mock spoken notes" -> docs/mocks/mock_spoken_wor_v1.png, approved: "spaced
# trapezoids for each word just like WOR"). WoR (WOR_microphone_gameplay.mp4, 720p = 1 px a unit; vocals_highway scripts)
# draws no bar in the highway: the bottom outline itself rises into a flat-topped bump per spoken word, the line under
# it cut (vocals_spoken_word_mask_bar: outline_mask, multiply = black at the line's own coverage), the sung part a
# yellow bar at the base inside the bump (cyan in star power), a missed word an empty bump. The DE's spoken sprites
# (theme field a53e0834) get a blank texture of our own, so the plugin finds them and lays a pool of 4-piece bumps
# (left cap, stretched middle, right cap, fill: root children) over them, every word its own full-size bump: flat top
# SPK_TOP_MIN wide (the word's length when longer) from the word's start, caps outside, at least SPK_GAP of line
# between bumps (an overlapping one is pushed right; the push is kept per word, so a bump never jumps back).
SPK_SRC_TEX = 'WoR_HUD_vspk_src'
SPK_TEX = ['WoR_HUD_vspk_l', 'WoR_HUD_vspk_m', 'WoR_HUD_vspk_r', 'WoR_HUD_vspk_f']
SPK_POOL = 12
SPK_H, SPK_CAP, SPK_TOP_MIN, SPK_GAP = 11.0, 4.5, 32.0, 8.0     # canvas units (WoR f0240: base 41, top 32, 11 high)
SPK_LINE_TOP = 133.0                         # root y of bottom_outline_middle (OUTLINE_TEX: bright row 2.5 units down)
SPK_PIECE_Y, SPK_PIECE_H = SPK_LINE_TOP - 15.0, 32.0             # the pieces' top (root y) and height
SPK_MARGIN = 2.0                             # flat base line left of a left cap (right of a right cap) in its piece
SPK_CAP_W = 8.0                              # cap piece width: margin + cap + 1.5 of flat top
SPK_PX = 4                                   # texels per canvas unit
SPK_FILL_H = 16.0                            # fill sprite height (bar 5.5 units + its glow), centred SPK_FILL_DY below the bright row
SPK_FILL_DY = 0.25
SPK_FILL_RGB, SPK_FILL_SP_RGB = NOTE_RGB, (40, 220, 255)

# ------------------------------------------------------------------------------------------------------------- 2.12
# mock_vocal_wor_v3 (user 2026-11-29: "take into account the WOR full band gameplay ... it needs to be as accurate as
# possible"; approved with the note ends "As WoR"): every vocal element measured on WoR's full-band footage, the
# measures in tools/data/vocal_wor_v3.npz (tools/wor_vocal_cal_v3.py). Canvas y = root y + CANVAS_Y0 (the 2.11 run:
# the top line's bright row at canvas 63.09 = root 33.5, the bottom one's at 165.09 = root 135.5); pitch_area y =
# root y - 48 (now_bar 30 + pitch_area 18), no scale.
V3_CAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'vocal_wor_v3.npz')
CANVAS_Y0 = 29.59
PITCH_Y0 = CANVAS_Y0 + 48.0
LINE_DY = {'top': 3.1, 'bottom': 2.1}         # 1. the lines (fit of the whole rail profile), the arrowheads with them
PANEL_D = (0.9, 4.0)                          # 2. the meter panel (box, lamps, xN, phrase box, SP tube): right, down
DIV_K = 0.2                                   # 3. the dividers' grey x DIV_K (WoR ~13 against our 66)
# 4. arrowheads: WoR's white part 6.0 wide x 7.0 tall (x SPIKE_K, the mock's calibration of our texture's box), its
# top at canvas SPIKE_BASE[0] (the top arrow) / bottom at [1] (the bottom one), over a dark rim on the line (base side),
# above the lines (z 2) and the fills
SPIKE_ARROW = (6.0, 7.0)
SPIKE_BASE = (67.7, 168.3)   # 2.12b: +0.7 (user "Yes, fix arrows": run 010626 measured them 0.6-0.8 above WoR's)
# 2.12b (user "make sure they're darkened and placed correctly"): WoR's rim darkens the line's 2 rows next to the base
# (top: rows 65 half, 66 full; bottom: 168, 169; not 64 / 170) -> out 2.0 (was 2.6); WoR's arrow core peaks at
# ~(216,225,217) with the now line's glow, ours saturated at 255 -> the arrow's RGB x SPIKE_RGB_K
SPIKE_RIM = dict(w=7.0, out=2.0, inn=0.8, a=0.85, blur=0.45)
SPIKE_RGB_K = 0.84
SPIKE_ROOM, SPIKE_SW, SPIKE_Z = 4.0, 10.0, 2.4   # the sprite: rim room beyond the base, width (units), z
SPIKE_PX = 8                                  # texels a unit while drawing
# 2.12c (mock_arrows_needle_v2, user "0.95 still but make the shadow darker"): the arrowheads are WoR's own needle
# texture (_spike), size s x WoR's 24 x 16 units (fit to the footage median: 0.95), dark pixels' alpha 1-(1-a)^shadow_k.
# Placed by the fit: the sprite's top at canvas y `top`, its centre dx from our now line's x (ours 406.2 on the canvas;
# the fit's centres 406.0 top, 406.75 bottom). Replaces SPIKE_BASE / RIM / RGB_K (kept for _spike_212b).
# 2.13: run 020422 (1v) measured the top arrow 0.7 and the bottom 0.35 units higher than WoR from their lines (the
# game draws sprites ~0.7 higher than the mock model): top 62.75 -> 63.45, bottom 157.0 -> 157.35.
SPIKE_NEEDLE = dict(s=0.95, shadow_k=3.0, top={'down': 63.45, 'up': 157.35}, dx={'down': -0.2, 'up': 0.55})
NOW_BOX = (NOW_BOX[0], NOW_BOX[1] + LINE_DY['top'], NOW_BOX[2], NOW_BOX[3] + LINE_DY['bottom'] - LINE_DY['top'])
# 5. the green line's glow one-sided (NOW_G_HALO_PROF + WoR's glow minus 2.11's, by signed distance; out of the core)
NOW_G_HALO_W = 56.0
# 6. notes: WoR's measured cross-section (V) and end walls (Hw, as WoR: user "As WoR"); the game draws the sprite
# NOTE_QK x the 17-row tube's 32/17 (calibrated on the 2.11 run)
NOTE_QK = 1.15
NOTE_END_HPEAK, NOTE_WALL_DX = 0.99, 0.9
# 7. the sung fill: WoR's core colour, its edges falling as WoR's (a grey factor by the texel's alpha, so the star
# power cyan keeps its hue)
PAINT_RGB = (253, 231, 9)
# 8. the phrase-end bars (vocals_create_phrase_marker: white, rgba 110,110,110,160): grey 73 (45 over a dark venue),
# set by the plugin (kPhraseMarkRgba; a script swap of vocals_create_phrase_marker stopped the game at the song's start)
PHRASE_MARK_RGBA = (73, 73, 73, 160)
# 9. spoken: bumps touch (no line between them), caps 6.6, 10.9 high; the sung bar 6.9 tall centred 0.5 above the
# line's bright row, soft (sigma 0.9), from 3 units inside the flat top; WoR's yellow / star power cyan
SPK_H, SPK_CAP, SPK_GAP = 10.9, 6.6, 0.0
SPK_LINE_TOP += LINE_DY['bottom']
SPK_PIECE_Y = SPK_LINE_TOP - 15.0
SPK_CAP_W = SPK_MARGIN + SPK_CAP + 1.5
SPK_FILL_BAR, SPK_FILL_SIGMA, SPK_FILL_IN = 6.9, 0.9, 3.0
SPK_FILL_H, SPK_FILL_DY = 14.0, -0.5
SPK_FILL_RGB, SPK_FILL_SP_RGB = (247, 236, 34), (18, 201, 212)
# 10. star power: WoR's top glow (aqua-white, Tv x Ex) and the glow under the lyrics (Lv x El), each a sprite short of
# the canvas's full width (the ultrawide add-on stretches full-width sprites over the whole screen: 2.11's never faded
# inside the 16:9 area); the blue fill +9 (WoR +8..14 over a dark venue; 2.11 +41)
SP_GLOW_BOX = (386.0, 38.0, 1272.0, 102.0)        # canvas x0, y0, x1, y1 (WoR: nothing left of the panel's edge, x 388)
SP_LOW_TEX = 'WoR_HUD_vsp_glow2'
SP_LOW_BOX = (96.0, 198.0, 1264.0, 230.0)
SP_BG_RGB = (0, 0, 14)
SP_BG_BOX = (0.0, 34.0 + LINE_DY['top'], 1280.0, 104.0 + LINE_DY['bottom'] - LINE_DY['top'])   # root (x from the canvas)

# ------------------------------------------------------------------------------------------------------------- 2.16
# The polish list (docs/HANDOFF.md section 4, tools/mock_polish_v1.py; user 2026-12-02: every item approved as mocked,
# and "Pad to powers of two" for the spoken bumps). Canvas rows are the 3g1v runs' (root y + CANVAS_Y0, drawn DRAW_DY
# higher, as the mock models every sprite).
DRAW_DY = 0.7
# vspk: the texture converter pads a non-power-of-two texture top-left (tests/run_offline.py), so the 40 x 128 caps
# drew 10.1 x 40 / 64 = 6.3 units wide and the 16 x 56 fill 12.25 tall, 0.9 high. Now the caps are SPK_POT wide (art
# left, the rest clear) and the fill SPK_POT tall (art centred); the desc dims grow so the art keeps its size and place
SPK_POT = 64
# 4.1: WoR's vocalist-only star power glow is saturated cyan (2.12's mint came from frames where the guitarists were in
# star power too); the same shapes, the glow under the lyrics 1.24x as strong
SP_GLOW_RGB, SP_GLOW_GAIN = (43, 255, 250), {'top': 1.0, 'low': 1.24}
# 4.3: the green now line's glow vs WoR's by signed distance (units, negative = trailing): its green over the strip
# (G over max(R, B)) x NOW_GAIN, no red or blue within NOW_CORE_HW of the line; the bolt pure green, 1.18x (2.12's
# colours kept: the halo is refitted on 2.12's line)
NOW_GAIN = ((-16, 1.0), (-14, 1.45), (-12, 1.53), (-9, 1.75), (-6, 1.63), (-4, 1.57), (-1.5, 1.18), (1.5, 1.18),
            (2, 2.8), (3, 2.8), (4, 2.3), (6, 1.6), (8, 1.0))
NOW_CORE_HW, NOW_BOLT_K = 1.5, 1.18
NOW_GLOW_212, NOW_CORE_212 = NOW_GLOW, NOW_CORE
NOW_GLOW, NOW_CORE = (0, round(NOW_GLOW[1] * NOW_BOLT_K), 0), (0, round(NOW_CORE[1] * NOW_BOLT_K), 0)
# 4.4: the strip under the top line as WoR's: transmission BG_T_TOP at the line easing to 1 - HIGHWAY_BG_ALPHA over
# BG_T_RUN units from canvas y BG_T_Y (t = flat + (top - flat) (1 - dy / run)^1.5; bG becomes a black gradient
# texture); no shadow under the top line (its own outline texture, rows OUTLINE_SHADOW clear). 4.5: both lines' bright
# rows (OUTLINE_LINE, WoR's outline.png rows 1..6) x LINE_K
BG_TEX, BG_T_TOP, BG_T_RUN, BG_T_Y = 'WoR_HUD_v_bg', 0.64, 13.0, 68.5
OUTLINE_TOP_TEX, OUTLINE_LINE, OUTLINE_SHADOW, LINE_K = 'WoR_HUD_v_outline_top', (0, 7), (7, 16), 0.83
# 4.12 / 4.13: the lyric colours: set with LYRIC_RGBA near the top (2.16a; SCRIPTS reads them at import)
assert LYRIC_RGBA['upcoming'] == (243, 239, 224, 255) and LYRIC_RGBA['sung'] == (95, 81, 220, 255)
# 4.14: the lyric band shaded as WoR's: LYRIC_BAND_SHADE[0] over its top rows easing to [1] by row [2] + [3], a soft
# bottom (LYRIC_BAND_SOFT x the last opacity, a row each); 34 units tall (2.15: 32), its top where it was. The shading
# rides in the texture, the sprite at alpha 1
LYRIC_BAND_Y, LYRIC_BAND_H, LYRIC_BAND_A = LYRIC_BAND_Y + 1.0, 34.0, 1.0
LYRIC_BAND_SHADE, LYRIC_BAND_SOFT = (0.89, 0.8, 172, 10.0), (0.75, 0.5, 0.25, 0.1)
# 4.15: the meter box's left rim MB_DX further left (WoR 136.0, ours 141.3); the meter's red lamp drawn longer to meet
# it, its right end (the meter art's first separator, texel column MB_SEP_U) fixed. 4.16: the stripe in WoR's darker
# blue (x (64,71,121) / (79,98,157)), the star power multipliers' "x" grey-white (x (0.88, 1, 0.93) on its green),
# the grade words 0.9 tall (WoR's EXCELLENT 18 rows, ours 20)
MB_DX, MB_SEP_U = -5.3, 48.5
BACKING = (BACKING[0] + MB_DX,) + BACKING[1:]
STRIPE = (STRIPE[0] + MB_DX,) + STRIPE[1:]
FRAME_BLUE = (62, 69, 118)
MULT_STYLE['sp'] = ((207, 235, 219),) + MULT_STYLE['sp'][1:]
WORD_H = 18.0
# 4.6: the phrase-end bars as WoR's: grey PMARK_GREY over a dark venue (the DE's alpha 160 kept), no cap above the top
# line, a hard start at drawn row PMARK_ROWS[0], full to [1], linear to 0 at [2] (the mock: 57 (165 - y) / 6 on pixel
# rows 72..164). The DE's bar (vocals_create_phrase_marker: a child of note_scale, 7 x (30 + its 75) units, its top 15
# above note_scale's: root PMARK_ROOT[0], PMARK_ROOT[1] long, in every layout; measured top edge at drawn row 62.0 in
# run 023418 = root 33.1) keeps its place and size: the plugin gives it PMARK_TEX, whose alpha cuts it to WoR's rows
PMARK_GREY = 57.0
PHRASE_MARK_RGBA = (round(PMARK_GREY * 255 / 160),) * 3 + (160,)
PMARK_ROWS = (72.0, 159.5, 165.5)
PMARK_ROOT = (48.0 - 15.0, 30.0 + 75.0)
PMARK_TEX = 'WoR_HUD_v_pmark'
# 4.9: WoR's sung fill glows by its distance d behind the now line: FWHM (bar included) SWELL_FW[0] to SWELL_D[0],
# easing to SWELL_FW[1] by SWELL_D[1], none further (mock_polish_v1.fill_swell: a Gaussian beyond the bar's solid edge,
# half max (FWHM - bar) / 2 out, max with the fill). Replaces 2.08's trail, which was keyed to the stretch's own end and
# gone 0.25 s after it stopped growing: the swell follows the position, so a sung stretch keeps it until it scrolls on.
# Pieces on a fixed grid behind the line, SWELL_STEP apart, each a tent SWELL_STEP either side (the tents sum to 1): the
# plugin gives each piece of fill a pool sprite (SWELL_POOL, Add, over the fill) at the tent's place, its alpha the
# fill's share of the tent (so a fill's end fades over ~a step, the mock's 1.5-unit blur), its texture the profile for
# the piece's FWHM (SWELL_FWS, SWELL_FW_Q apart): the glow minus the fill's own light, so fill + swell = max(fill, glow)
SWELL_FW, SWELL_D = (28.0, 14.0), (55.0, 100.0)
SWELL_STEP, SWELL_FW_Q, SWELL_POOL, SWELL_PAD = 2.5, 0.5, 64, 20.0
# 2026-12-02 (user: "too much blur on hitting notes"; docs/mocks/mock_vocal_blur_v1.png A, "Build all four"): WoR's sung
# bar stays crisp with a thin glow (wor720s s115): the swell is off (the plugin keeps its pool sprites at alpha 0), the
# fill keeps only its own glow (FILL_GLOW / FILL_GLOW_GAIN)
SWELL_ON = False
SWELL_SOLID = 200.0 / 253.0              # the mock's solid fill (R > 200 of PAINT_RGB's 253): the glow starts there
SWELL_FWS = [SWELL_FW[1] + SWELL_FW_Q * i for i in range(round((SWELL_FW[0] - SWELL_FW[1]) / SWELL_FW_Q) + 1)]
SWELL_TEX = [f'WoR_HUD_vswell_{i}' for i in range(len(SWELL_FWS))]
# 4.10: WoR keeps the yellow outline round a star power fill: a RING_W ring inside the fill's box, in RING_RGB, over the
# fill and its swell (mock: every cyan block ringed). Three pool sprites per fill: the top / bottom bars (RING_TEX[0], one
# texture across the box's height, stretched along the stretch) and the ends (RING_TEX[1], [2]); an end only where the
# stretch meets the note's own wall (the mock ringed the stretch growing at the line too; WoR's outline has no wall there)
RING_W, RING_RGB, RING_Z = 2.0, NOTE_RGB_216, 2.215
RING_TEX = ['WoR_HUD_vring_h', 'WoR_HUD_vring_l', 'WoR_HUD_vring_r']
UI_TEX += SWELL_TEX[1:] + [PMARK_TEX]
_V3 = {}


def v3_cal():
    import numpy as np
    if not _V3:
        with np.load(V3_CAL) as d:
            _V3.update({k: d[k] for k in d.files})
    return _V3


PAINT_SWAPS = [('vocals_setup_paint_material', 'WoR_HUD_vocal_paint_setup', 'off'),
               ('vocals_paint_star_power_on', 'WoR_HUD_vocal_paint_sp_on', 'on'),
               ('vocals_paint_star_power_off', 'WoR_HUD_vocal_paint_sp_off', 'off')]


def paint_scripts():
    out = ''
    for de, ours, state in PAINT_SWAPS:
        out += (f'Script {ours} [\n'
                '\t:i if NOT $GotParam$$player$\n\t\t:i $player$ = %i(1)\n\t:i endif\n'
                f'\t:i ${ours}_orig$$player$ = %GLOBAL%$player$\n'
                '\t:i if $[4c1beb8d]$$value$ = $WoR_HUD_sp_highway$\n'
                f'\t\t:i $WoR_HUD_vocal_paint_colours$$player$ = %GLOBAL%$player$$state$ = ${state}$\n'
                '\t:i endif\n'
                '\t:i endfunction\n]\n\n'
                f'Script {ours}_orig [\n'
                f'\t:i $printf$%s("WoR_HUD: {ours} placeholder ran, plugin swap missing")\n'
                '\t:i endfunction\n]\n\n')
    out += ('Script WoR_HUD_vocal_paint_colours [\n'
            '\t:i $VocalsHighway_GetId$$player$ = %GLOBAL%$player$\n'
            '\t:i if NOT $ScreenElementExists$$id$ = :s{%GLOBAL%$vocals_highway_id$$child$ = $ekgelement$:s}\n'
            '\t\t:i return\n\t:i endif\n'
            '\t:i $VocalsHighway_GetMaterial$$player$ = %GLOBAL%$player$\n')
    for k, state in enumerate(('on', 'off')):
        out += f'\t:i {"if" if k == 0 else "else"} {"(%GLOBAL%$state$ = $on$)" if k == 0 else ""}\n'.replace('else \n', 'else \n')
        for i, (x, y, z, w) in enumerate(PAINT_WOR[state]):
            out += ('\t\t:i $SetMaterialProperty$$mat$ = %GLOBAL%$vocals_highway_material_text$'
                    f'$prop$ = %s("m_psColors{i}")$x$ = %f({x})$y$ = %f({y})$z$ = %f({z})$w$ = %f({w})\n')
    out += '\t:i endif\n\t:i endfunction\n]\n\n'
    # sprite paint (the engine runs vocals_create_paint for each sung segment, hit = paint_hit / paint_miss /
    # paint_default, at the sung pitch, and stretches the returned stretch_id along it): with the WoR theme a hit
    # segment is a solid fill inside the note (yellow, cyan in star power), misses invisible
    cy, sp = PAINT_RGB, PAINT_SP_RGB
    out += ('Script WoR_HUD_vocal_create_paint [\n'
            '\t:i if NOT ($[4c1beb8d]$$value$ = $WoR_HUD_sp_highway$)\n'
            '\t\t:i $WoR_HUD_vocal_create_paint_orig$ isNull\n'
            '\t\t:i return$id$ = %GLOBAL%$id$$stretch_id$ = %GLOBAL%$stretch_id$\n'
            '\t:i endif\n'
            '\t:i $VocalsHighway_GetId$$player$ = %GLOBAL%$player$\n'
            '\t:i %GLOBAL%$vocals_highway_id$.$desc_resolvealias$$name$ = $alias_note_scale$$param$ = $note_scale$\n'
            f'\t:i $WoR_rgba$ = {_qb_rgba(cy + (0,))}\n'
            '\t:i if (%GLOBAL%$hit$ = $paint_hit$)\n'
            f'\t\t:i $WoR_rgba$ = {_qb_rgba(cy + (255,))}\n'
            '\t\t:i if (~$WoR_HUD_vocal_sp$ = %i(1))\n'
            f'\t\t\t:i $WoR_rgba$ = {_qb_rgba(sp + (255,))}\n'
            '\t\t:i endif\n'
            '\t:i endif\n'
            '\t:i $CreateScreenElement$:s{$parent$ = %GLOBAL%$note_scale$$type$ = $ContainerElement$'
            '$just$ = :a{$left$$center$:a}$Pos$ = %GLOBAL%$Pos$$z_priority$ = %i(6):s}\n'
            '\t:i $container_id$ = %GLOBAL%$id$\n'
            '\t:i $CreateScreenElement$:s{$parent$ = %GLOBAL%$container_id$$local_id$ = $note_left$$type$ = $SpriteElement$'
            '$just$ = :a{$left$$center$:a}$texture$ = $WoR_HUD_blank$$dims$ = %vec2(1.0,1.0)$alpha$ = %f(0.0):s}\n'
            '\t:i $CreateScreenElement$:s{$parent$ = %GLOBAL%$container_id$$local_id$ = $note_middle$$type$ = $SpriteElement$'
            f'$just$ = :a{{$left$$center$:a}}$texture$ = ${PAINT_TEX}$$dims$ = %vec2(1.0,{PAINT_H:.1f})'
            '$rgba$ = %GLOBAL%$WoR_rgba$:s}\n'
            '\t:i $middle_id$ = %GLOBAL%$id$\n'
            '\t:i $CreateScreenElement$:s{$parent$ = %GLOBAL%$container_id$$local_id$ = $note_right$$type$ = $SpriteElement$'
            '$just$ = :a{$left$$center$:a}$texture$ = $WoR_HUD_blank$$dims$ = %vec2(1.0,1.0)$alpha$ = %f(0.0):s}\n'
            '\t:i return$id$ = %GLOBAL%$container_id$$stretch_id$ = %GLOBAL%$middle_id$\n'
            '\t:i endfunction\n]\n\n'
            'Script WoR_HUD_vocal_create_paint_orig [\n'
            '\t:i $printf$%s("WoR_HUD: vocal create paint placeholder ran, plugin swap missing")\n'
            '\t:i endfunction\n]\n')
    return out


DE_NOW_BAR = dict(x=121.0, w=32.0)        # the DE's now_bar in the highway root: pos x, dims w (just right)
DE_PITCH_AREA = dict(x=17.0, w=20.0)      # pitch_area in now_bar: pos x, dims w (just centre)


def now_line_root_x():
    """1.93: the visible now line's x in the vocal highway root (WoR_now_line's centre: now_bar's left edge + pitch_area's
    left edge + NOW_BOX x). 118: 929 px in the 2560x1080 frames (root 288, 1.5 px a unit, 320 px bars), measured 928."""
    bar_left = DE_NOW_BAR['x'] + NOW_BAR_DX - DE_NOW_BAR['w']
    area_left = DE_PITCH_AREA['x'] - DE_PITCH_AREA['w'] / 2
    return bar_left + area_left + NOW_BOX[0]


def _paint_tex():
    """The fill of a sung note segment: white (tinted by the segment's rgba), soft top and bottom edges."""
    import numpy as np
    h, w = 32, 16
    y = np.abs(np.linspace(-1, 1, h))
    a = np.clip((1.0 - y) / 0.25, 0, 1)                       # the outer eighth fades
    v = 1.0 - 0.18 * y ** 2                                    # a little brighter in the middle
    rgb = np.repeat((v * 255)[:, None], w, 1)
    al = np.repeat((a * 255)[:, None], w, 1)
    return Image.fromarray(np.dstack([rgb, rgb, rgb, al]).astype(np.uint8), 'RGBA')


_NOTE_OUTER = {}


def note_outer(i):
    """2.14: band i's outline box as fractions of the note sprite (left, right, top, bottom): along the note where the
    texture's alpha falls to FILL_END_TH of its peak (the end walls' glow included), up and down where the walls' outer
    flanks cross FILL_SIDE_TH (interpolated). The sung fill covers exactly this."""
    import numpy as np
    if i not in _NOTE_OUTER:
        a = np.asarray(_note(i))[..., 3].astype(float) / 255.0
        H, W = a.shape
        pk = a.max()
        xs = np.nonzero(a.max(0) >= FILL_END_TH * pk)[0]
        col = a[:, (xs.min() + xs.max()) // 2]
        th = FILL_SIDE_TH * col.max()
        top = next(y for y in range(H) if col[y] >= th)
        bot = next(y for y in range(H - 1, -1, -1) if col[y] >= th)
        # sub-texel crossings (texel y covers [y, y + 1), its value at y + 0.5)
        yt = top - 0.5 + (th - col[top - 1]) / (col[top] - col[top - 1]) if top > 0 else 0.0
        yb = bot + 0.5 + (col[bot] - th) / (col[bot] - col[bot + 1]) if bot + 1 < H else float(H)
        _NOTE_OUTER[i] = (xs.min() / W, (xs.max() + 1) / W, yt / H, yb / H)
    return _NOTE_OUTER[i]


def fill_height():
    """the fill's nominal height (canvas units): 2.14 the outline's box (note_outer) on the note sprite's nominal
    height (NOTE_H_CANVAS x the tube's 32/17)"""
    o = note_outer(0)
    return (o[3] - o[2]) * NOTE_H_CANVAS * 32 / 17


def _box_blur(n, length, pad, sigma):
    """n samples over [0, length + 2 pad]: a box [pad, pad + length] blurred by a Gaussian of sigma (units)"""
    import math
    import numpy as np
    x = (np.arange(n) + 0.5) / n * (length + 2 * pad)
    r = math.sqrt(2) * sigma
    erf = np.vectorize(math.erf)
    return 0.5 * (erf((x - pad) / r) - erf((x - pad - length) / r))


def fill_mid(i):
    """band i's middle length (canvas units)"""
    return FILL_BANDS[i] * 2 ** 0.25


def _fill_tex(i):
    """1.94: the plugin's sung-note fill: white (tinted to the outline's colour). 2.08: the stretch's box blurred
    FILL_BLUR units on all four edges, for band i's middle length; the sprite spans the box + FILL_PAD each side (the
    plugin lays it so). 2.05-2.07: one 16 x 64 texture, top / bottom FILL_SOFT smoothstep, hard ends."""
    import numpy as np
    # 2.14: opaque across (hard ends: the sprite spans the stretch exactly), soft above / below only (FILL_EDGE), with a
    # glow (FILL_GLOW) there; one profile for every band (the band textures stay, the plugin still picks by length)
    w, h = 16, 128
    fh = fill_height()
    y = (np.arange(h) + 0.5) / h * (fh + 2 * FILL_PAD) - FILL_PAD - fh / 2      # units from the box's middle
    d = np.abs(y) - fh / 2                                                       # units outside the box (< 0 inside)
    import math
    edge = 0.5 * (1 - np.vectorize(math.erf)(d / (math.sqrt(2) * FILL_EDGE)))
    glow = FILL_GLOW_GAIN * np.exp(-0.5 * (np.maximum(d, 0) / FILL_GLOW) ** 2)
    col = np.clip(np.maximum(edge, glow), 0, 1)
    al = np.repeat(col[:, None], w, 1)
    wh = np.full((h, w), 255.0)
    return Image.fromarray(np.dstack([wh, wh, wh, (al * 255).round().clip(0, 255)]).astype(np.uint8), 'RGBA')


def trail_height():
    """the trail sprite's nominal height: the fill's at its tallest (1 + TRAIL_K) + TRAIL_PAD each side"""
    return fill_height() * (1 + TRAIL_K) + 2 * TRAIL_PAD


def _trail_tex(i):
    """2.08: the swell behind the now line for a stretch TRAIL_LENS[i] long (right end = the line): (1 + TRAIL_K (1 -
    d / TRAIL_D)) the fill's height at d units back, blurred TRAIL_BLUR; the sprite spans it + TRAIL_PAD each side"""
    import numpy as np
    from PIL import ImageFilter
    L, fh = TRAIL_LENS[i], fill_height()
    W, H = L + 2 * TRAIL_PAD, trail_height()
    k = 6.0                                                    # px a unit while drawing
    m = np.zeros((int(round(H * k)), int(round(W * k))))
    xs = (np.arange(m.shape[1]) + 0.5) / k - TRAIL_PAD          # units from the stretch's start
    ys = (np.arange(m.shape[0]) + 0.5) / k - H / 2
    for j, x in enumerate(xs):
        if 0 <= x <= L:
            hh = fh * (1 + TRAIL_K * max(0.0, 1 - (L - x) / TRAIL_D)) / 2
            m[np.abs(ys) <= hh, j] = 1.0
    im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(TRAIL_BLUR * k))
    a = im.resize((128 if W < 40 else 256, 64), Image.LANCZOS)
    wh = Image.new('L', a.size, 255)
    return Image.merge('RGBA', (wh, wh, wh, a))


def _now_halo(rgb, width, prof):
    """the now line's wide glow (2.08 star power, 2.09 also green): rgb, alpha by distance from the centre (prof, units)
    over width units; uniform along the line (additive)"""
    import numpy as np
    w, h = 128, 16
    d = np.abs((np.arange(w) + 0.5) / w * width - width / 2)
    dd, aa = zip(*prof)
    al = np.repeat((np.interp(d, dd, aa) * 255)[None, :], h, 0)
    planes = [np.full((h, w), float(c)) for c in rgb]
    return Image.fromarray(np.dstack(planes + [al]).astype(np.uint8), 'RGBA')


def _bolt_mean(core, glow):
    """The green bolt's mean additive light by column (RGB, 0..255, 128 columns across its sprite) over its NOW_FRAMES
    frames and their rows"""
    import numpy as np
    acc = 0.0
    for i in range(NOW_FRAMES):
        a = np.asarray(_lightning(core, glow, 11 + i, NOW_ZIG['g'])).astype(float)
        acc = acc + (a[..., :3] * a[..., 3:] / 255.0).mean(0)
    return acc / NOW_FRAMES


def _now_ghalo():
    """2.16 (polish 4.3, mock_polish_v1.now_glow): the green line's glow as WoR's. 2.12's line by column (its halo plus
    the bolt's mean light, 2.12 colours) -> the target: green over max(R, B) x NOW_GAIN, no red or blue within
    NOW_CORE_HW; the new halo = the target minus the new bolt's mean light (pure green, NOW_BOLT_K), its colour per
    column (Add blend: any light up to 255 a channel)"""
    import numpy as np
    old = np.asarray(_now_ghalo_212()).astype(float)[0]                  # every row the same: (128, 4)
    w = old.shape[0]
    d = (np.arange(w) + 0.5) / w * NOW_G_HALO_W - NOW_G_HALO_W / 2
    bw = NOW_BOX[2] * NOW_W_SCALE
    db = (np.arange(128) + 0.5) / 128 * bw - bw / 2

    def at_d(prof):
        return np.stack([np.interp(d, db, prof[:, c], left=0, right=0) for c in range(3)], 1)
    b_old, b_new = at_d(_bolt_mean(NOW_CORE_212, NOW_GLOW_212)), at_d(_bolt_mean(NOW_CORE, NOW_GLOW))
    halo = old[:, :3] * old[:, 3:] / 255.0
    tot = halo + b_old
    g = np.interp(d, [k for k, _ in NOW_GAIN], [v for _, v in NOW_GAIN], left=1.0, right=1.0)
    tgt = tot.copy()
    tgt[:, 1] += (g - 1.0) * np.clip(tot[:, 1] - tot[:, [0, 2]].max(1), 0, None)
    # red / blue: the halo's own (the mock kept the old bolt's tint wherever its zigzag left the core: averaged here
    # it would be a static whitish band at 1.5..2.5 units; WoR's bolt has none), none in the core
    core = np.abs(d) < NOW_CORE_HW
    tgt[:, 0], tgt[:, 2] = np.where(core, 0.0, halo[:, 0]), np.where(core, 0.0, halo[:, 2])
    new = np.clip(tgt - b_new, 0, None)
    al = np.clip(new.max(1) / 255.0, 0, 1)
    rgb = np.where(al[:, None] > 1e-4, new / np.maximum(al[:, None], 1e-4), 0).clip(0, 255)
    row = np.concatenate([rgb, al[:, None] * 255], 1)
    return Image.fromarray(np.repeat(row[None], 16, 0).round().clip(0, 255).astype(np.uint8), 'RGBA')


def _now_ghalo_212():
    """2.12 (mock_vocal_wor_v3 item 5): the green line's glow one-sided as WoR's: NOW_G_HALO_PROF (2.11, symmetric) plus
    WoR's glow minus 2.11's (G, quiet frames) by signed distance (x > 0 = ahead of the line), outside the bolt's core
    (|d| < 1 unchanged, full from 2 out), over NOW_G_HALO_W units"""
    import numpy as np
    c = v3_cal()
    w, h = 128, 16
    d = (np.arange(w) + 0.5) / w * NOW_G_HALO_W - NOW_G_HALO_W / 2
    dd, aa = zip(*NOW_G_HALO_PROF)
    a0 = np.interp(np.abs(d), dd, aa, right=0)
    k = np.clip((np.abs(d) - 1.0) / 1.0, 0, 1)
    delta = np.interp(d, c['DQG'], c['gw'][:, 1] - c['go'][:, 1], left=0, right=0) / NOW_G_HALO_RGB[1]
    al = np.clip(a0 + k * delta, 0, 1)
    planes = [np.full((h, w), float(v)) for v in NOW_G_HALO_RGB]
    return Image.fromarray(np.dstack(planes + [np.repeat((al * 255)[None, :], h, 0)]).round().astype(np.uint8), 'RGBA')


def _fill_grey():
    """2.12 (mock_vocal_wor_v3 item 7): the sung fill's brightness by its alpha as WoR's: (alpha levels, factor) for
    the fill / trail textures' grey (2.11 measured with its (255,255,54) tint: brightness 255 x alpha; WoR's (R+G)/2 at
    the same distance from the centre over PAINT_RGB's); a plateau maps to its most central value; factor <= 1"""
    import numpy as np
    c = v3_cal()
    fo, fw, Qf = c['fo'], c['fw'], c['Qf']
    lo, lw = [], []
    for side in (Qf >= 0, Qf <= 0):
        o = ((fo[side, 0] + fo[side, 1]) / 2)
        w = ((fw[side, 0] + fw[side, 1]) / 2)
        q = np.abs(Qf[side])
        order = np.argsort(q)
        lo.append(o[order])
        lw.append(w[order])
    o, w = (lo[0] + lo[1]) / 2, (lw[0] + lw[1]) / 2                    # centre -> edge
    kb, kw = [], []
    for v, t in zip(o[::-1], w[::-1]):                                  # edge -> centre
        if not kb or v > kb[-1] + 0.5:
            kb.append(float(v))
            kw.append(float(t))
        else:
            kw[-1] = float(t)
    a = np.array(kb) / 255
    t = (PAINT_RGB[0] + PAINT_RGB[1]) / 2
    g = np.clip(np.array(kw) / np.maximum(t * a, 1e-3), 0, 1)
    # the plateau (alpha 1: WoR's centre) joins the edge's level smoothly: no ring where the texture's alpha leaves 1
    keep = (a <= 0.95) | (np.arange(len(a)) == len(a) - 1)
    a, g = a[keep], g[keep]
    a[-1], g[-1] = 1.0, 1.0
    return a, g


def _grey_by_alpha(im):
    """the fill / trail texture's white scaled by _fill_grey at each texel's alpha"""
    import numpy as np
    a = np.asarray(im).astype(float)
    lv, g = _fill_grey()
    f = np.interp(a[..., 3] / 255, lv, g, left=g[0], right=g[-1])
    a[..., :3] *= f[..., None]
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8), 'RGBA')


def _spk_profile():
    """WoR's outline texture's centre column (16 rows, 1 unit each): rgb, alpha (0..1)"""
    import numpy as np
    a = np.asarray(Image.open(os.path.join(ZIG, 'outline.png')).convert('RGBA')).astype(float)
    col = a[:, a.shape[1] // 2]
    rgb = col[:, :3].copy()
    rgb[OUTLINE_LINE[0]:OUTLINE_LINE[1]] *= LINE_K      # 2.16 (polish 4.5): the bump is the bottom line, dimmed as it
    return rgb, col[:, 3] / 255.0


def _pad_pot(im, w=None, h=None):
    """2.16: im on a power-of-two canvas (w x h): the art left, centred vertically; the margin clear, its colour the
    nearest edge texel's (no dark fringe where the art's edge is filtered)"""
    import numpy as np
    w, h = w or im.width, h or im.height
    assert w >= im.width and h >= im.height and not (w & (w - 1)) and not (h & (h - 1)), (im.size, w, h)
    a = np.asarray(im).astype(np.uint8)
    y0 = (h - im.height) // 2
    out = np.zeros((h, w, 4), np.uint8)
    out[y0:y0 + im.height, :im.width] = a
    out[y0:y0 + im.height, im.width:, :3] = a[:, -1:, :3]
    out[:y0, :, :3] = out[y0:y0 + 1, :, :3]
    out[y0 + im.height:, :, :3] = out[y0 + im.height - 1:y0 + im.height, :, :3]
    return Image.fromarray(out, 'RGBA')


def _spk_piece(kind):
    """A spoken bump piece, SPK_PX texels a unit, SPK_PIECE_H tall from root y SPK_PIECE_Y: the outline profile laid
    along the bump's path (by distance, so the slanted cap keeps the line's thickness) over the cut (black at the
    line's own coverage: the line under the bump hidden). kind: 'l' (base, cap up, top), 'm' (top only), 'r'."""
    import numpy as np
    rgb, al = _spk_profile()
    yb = SPK_LINE_TOP + 2.5 - SPK_PIECE_Y          # the bright row's centre, piece units
    yt = yb - SPK_H
    w = SPK_CAP_W if kind != 'm' else 4.0
    if kind == 'm':
        segs = [((-100.0, yt), (100.0, yt))]
    else:
        x0 = SPK_MARGIN
        segs = [((-100.0, yb), (x0, yb)), ((x0, yb), (x0 + SPK_CAP, yt)), ((x0 + SPK_CAP, yt), (100.0, yt))]
    ss = 4
    W, H = int(w * SPK_PX), int(SPK_PIECE_H * SPK_PX)
    xs = (np.arange(W * ss) + 0.5) / (SPK_PX * ss)
    ys = (np.arange(H * ss) + 0.5) / (SPK_PX * ss)
    X, Y = np.meshgrid(xs, ys)
    best = np.full(X.shape, 1e9)
    sd = np.zeros(X.shape)
    for (ax, ay), (bx, by) in segs:
        dx, dy = bx - ax, by - ay
        L = (dx * dx + dy * dy) ** 0.5
        tt = np.clip(((X - ax) * dx + (Y - ay) * dy) / (L * L), 0, 1)
        dist = np.hypot(ax + tt * dx - X, ay + tt * dy - Y)
        n = (-dy / L, dx / L)                               # the side below the path
        side = np.where((X - ax) * n[0] + (Y - ay) * n[1] >= 0, 1.0, -1.0)
        k = dist < best
        best[k], sd[k] = dist[k], (side * dist)[k]
    r = 2.5 + sd - 0.5                                     # texel row coordinate (row centres at k + 0.5)

    def sample(arr, rr):
        i = np.floor(rr).astype(int)
        f = rr - i
        a0 = np.where((i >= 0) & (i < len(arr)), arr[np.clip(i, 0, len(arr) - 1)], 0.0)
        a1 = np.where((i + 1 >= 0) & (i + 1 < len(arr)), arr[np.clip(i + 1, 0, len(arr) - 1)], 0.0)
        return a0 * (1 - f) + a1 * f
    pa = sample(al, r)
    prgb = np.dstack([sample(rgb[:, c] * al, r) for c in range(3)])   # premultiplied
    # the cut: black at the base line's coverage, where the bump is (right of the margin; all of the middle)
    cut = sample(al, Y - (yb - 2.5) - 0.5)
    if kind != 'm':
        cut = cut * np.clip((X - SPK_MARGIN) * SPK_PX, 0, 1)
    out_a = (pa + cut * (1 - pa)).reshape(H, ss, W, ss).mean(axis=(1, 3))
    out_rgb = prgb.reshape(H, ss, W, ss, 3).mean(axis=(1, 3))           # black adds nothing (premultiplied)
    un = np.where(out_a[..., None] > 1e-4, out_rgb / np.maximum(out_a[..., None], 1e-4), 0)
    im = Image.fromarray(np.dstack([np.clip(un, 0, 255), np.clip(out_a * 255, 0, 255)]).astype(np.uint8), 'RGBA')
    im = im.transpose(Image.FLIP_LEFT_RIGHT) if kind == 'r' else im
    return im if kind == 'm' else _pad_pot(im, w=SPK_POT)      # 2.16: 40 -> 64 wide, the art left (spk_dims)


def spk_dims(k):
    """2.16: the desc dims of spoken bump piece k (0 l, 1 m, 2 r, 3 f): the caps' art SPK_CAP_W wide in its
    int(SPK_CAP_W * SPK_PX) texels of SPK_POT, the fill's SPK_FILL_H tall in int(SPK_FILL_H * SPK_PX) of SPK_POT"""
    if k in (0, 2):
        return (SPK_CAP_W * SPK_POT / int(SPK_CAP_W * SPK_PX), SPK_PIECE_H)
    if k == 1:
        return (1.0, SPK_PIECE_H)
    return (1.0, SPK_FILL_H * SPK_POT / int(SPK_FILL_H * SPK_PX))


def _spk_fill():
    """2.12 (mock_vocal_wor_v3 item 9, mock_vocal_wor_v2.bar_fill): WoR's sung bar, SPK_FILL_BAR tall with soft edges
    (a box blurred SPK_FILL_SIGMA), white (tinted by the plugin), SPK_FILL_H tall, uniform across (the plugin stretches
    it)"""
    import numpy as np
    H = int(SPK_FILL_H * SPK_PX)
    y = (np.arange(H) + 0.5) / SPK_PX - SPK_FILL_H / 2
    a = _box_blur(H, SPK_FILL_BAR, (SPK_FILL_H - SPK_FILL_BAR) / 2, SPK_FILL_SIGMA)
    col = np.full((H, 16), 255.0)
    al = np.repeat((a * 255)[:, None], 16, 1)
    del y
    im = Image.fromarray(np.dstack([col, col, col, al]).round().clip(0, 255).astype(np.uint8), 'RGBA')
    return _pad_pot(im, h=SPK_POT)                       # 2.16: 56 -> 64 tall, centred (spk_dims)


def _spk_fill_211():
    """(2.11) The sung part of a spoken bump: a white bar 5.5 units tall (tinted by the plugin) with a soft glow above and
    below, SPK_FILL_H tall, uniform across (the plugin stretches it)"""
    import numpy as np
    H = int(SPK_FILL_H * SPK_PX)
    y = (np.arange(H) + 0.5) / SPK_PX - SPK_FILL_H / 2       # units from the centre
    core = np.clip((2.75 - np.abs(y)) * SPK_PX / 1.5, 0, 1)
    glow = 0.28 * np.exp(-np.maximum(np.abs(y) - 2.75, 0) ** 2 / (2 * 1.0 ** 2))
    a = np.maximum(core, glow)
    v = 255 * (0.82 + 0.18 * np.clip(1 - np.abs(y) / 2.0, 0, 1))
    col = np.repeat(v[:, None], 16, 1)
    al = np.repeat((a * 255)[:, None], 16, 1)
    return Image.fromarray(np.dstack([col, col, col, al]).astype(np.uint8), 'RGBA')


def _panel_in_v1(d, dy):
    """The panel in a band layout's v1 container (guitar + vocals): the vocal highway sits at y 0 there (the DE's
    vocals_create_highway with more than one player), dy from its 1-player y 430."""
    import desc_edit
    import wor_mp
    import wor_versus as V
    ox, oy = wor_mp.container_origins(d)['v1'][:2]
    pos = (-ox - wor_mp.G_CAL[0] + PANEL_D[0], dy - oy - wor_mp.G_CAL[1] + PANEL_D[1])   # 2.12: + PANEL_D (WoR's)
    a, b = V._element_bounds(d, 'v1')
    blk = d[a:b].replace('StructString desc = "Band_vocal_multiplier"', f'StructString desc = "{MULT_NAME}"', 1)
    blk = desc_edit.set_elem(blk, 'player_meter', pos=pos, dims=(1280, 720))
    try:
        blk = desc_edit.set_elem(blk, 'player_meter', just=(-1, -1))
    except ValueError:
        pass
    d = d[:a] + blk + d[b:]
    # 2026-10-27 (4-player band: the health lamps never showed, the meter logged alpha 1): the panel's backing is on
    # player_meter, whose z is the layout's (2 in hud_1g1v, 11 in hud_3g1v): the health meter and the strip go just above
    # it, or the backing covers them
    import re
    pa, pb = desc_edit._block_bounds(blk, re.search(r'StructQBKey local_id = player_meter\s*\n', blk).start())
    pm_z = float(re.search(r'z_priority = ([-\d.]+)', blk[pa:pb]).group(1))
    zs = {HEALTH_NAME: pm_z + 0.1, SP_NAME: max(SP_Z, pm_z + 0.2)}
    blocks = [E(child, 'descinterface', pos=pos, dims=(1280, 720), just=(-1, -1), z=zs[name], desc=name).render(0)
              for child, name in (('BAND_top_meter', HEALTH_NAME), ('vocal_multiplier_star', SP_NAME))]
    return wor_mp._append_children(d, 'v1', blocks)


def vocal_highway_desc(de_text):
    """Our copy of the DE's vocals_highway_wtde (section 0x196b50e4 of hud_shared_assets), the root moved to WoR's y."""
    import re
    d = de_text[de_text.index('SectionStruct 0x196b50e4'):]
    nxt = d.find('\nSectionStruct ', 10)
    if nxt > 0:
        d = d[:nxt]
    d = d.replace('SectionStruct 0x196b50e4', f'SectionStruct uidesc_{VH_NAME}', 1)
    d = d.replace('StructQBKey name = 0x196b50e4', f'StructQBKey name = uidesc_{VH_NAME}', 1)
    import desc_edit
    import wor_mp
    m = re.search(r'StructQBKey local_id = root\b', d)
    p = re.compile(r'StructFloatX2 Pos\s*\{\s*Floats \[([-\d.]+), ([-\d.]+)\]')
    mm = p.search(d, m.end())
    x, y = float(mm.group(1)), float(mm.group(2))
    d = d[:mm.start()] + f'StructFloatX2 Pos\n{{\n\tFloats [{x:.5f}, {y + VH_DY:.5f}]' + d[mm.end():]
    # the lyric band (the root's own bg_* row; the copies under NewElement1 / static_next_phrase_bg are other views):
    # 2.15 (mock A) bg_middle across the whole canvas (root x -x .. 1280 - x), plain black; the side pieces hidden
    d = _edit_first(d, 'bg_middle', lambda blk: _band(blk, -x))
    for lid in ('bg_left', 'bg_right'):
        d = _edit_first(d, lid, lambda blk: _set_alpha(blk, 0.0))
    d = desc_edit.set_elem(d, 'lyrics', pos=(303.0, LYRICS_Y))
    d = desc_edit.set_elem(d, 'now_bar', pos=(121.0 + NOW_BAR_DX, 30.0))     # the DE's: (121, 30)
    d = desc_edit.set_elem(d, 'fireball_bg', scale=(COMET_SCALE, COMET_SCALE))
    # 2.04: the comet and its particles on the now line (pitch_indicator's x anchor: pitch_area's centre, as the line)
    d = _edit_first(d, 'pitch_indicator', lambda blk: _anchor_x(blk, PITCH_INDICATOR_ANCHOR_X))
    # WoR's lines (OUTLINE_TEX): the middle pieces across the whole 16:9 canvas, the DE's end caps hidden
    # (2.16, polish 4.4: the top line without the shadow under it)
    for lid in ('top_outline_middle', 'bottom_outline_middle'):
        d = _edit_first(d, lid, lambda blk, lid=lid: _outline(blk, -x, LINE_DY[lid.split('_')[0]],
                                                              OUTLINE_TOP_TEX if lid.startswith('top') else OUTLINE_TEX))
    for lid in ('top_outline_left', 'top_outline_right', 'bottom_outline_left', 'bottom_outline_right'):
        d = _edit_first(d, lid, lambda blk: _set_alpha(blk, 0.0))
    # the highway's background: WoR's dim dark; its bg_rgba prop (the DE's teal) lands on a hidden stand-in
    # 2.16 (polish 4.4): its opacity a gradient (BG_TEX: WoR's lighter band under the top line), the sprite at alpha 1
    d = _edit_first(d, 'bG', lambda blk: _texture(_rgba(blk, HIGHWAY_BG_RGBA, 1.0), BG_TEX))
    d = _retarget_to_new_root_child(d, 'bg_rgba', 'WoR_bg_sink')
    # 2.09: WoR's highway turns dark blue in star power: a layer over bG (its box), under the notes and lyrics (z 1).
    # z is absolute across the desc: at 0.5 (the 2.09 run, band-20261111-004252) it covered the SP halo (WoR_now_halo,
    # 0.45) and tied with the line (0.5): the SP glow ~0.6x WoR's. 0.3: over bG (0), under the line's sprites (>= 0.44)
    d = wor_mp._append_children(d, 'window', [E('WoR_sp_bg', 'SpriteElement', pos=SP_BG_BOX[:2], dims=SP_BG_BOX[2:],
                                                 just=(-1, -1), z=0.3, alpha=0.0, texture=SP_BG_TEX).render(0)])
    d = wor_mp._append_children(d, 'root', [E('WoR_bg_sink', 'SpriteElement', dims=(4, 4), alpha=0.0,
                                               texture='WoR_HUD_blank').render(0)])
    # the now line (the plugin steps through the frames, green or cyan by WoR_HUD_vocal_sp) and the arrowheads
    xc, top, w, h = NOW_BOX
    kids = [E('WoR_now_halo', 'SpriteElement', pos=(xc, top), dims=(NOW_HALO_W, h), just=(0, -1), z=0.45, alpha=0.0,
              texture=NOW_HALO_TEX, blend='Add').render(0),   # 2.08: star power only (the plugin fades it with the flag)
            E('WoR_now_ghalo', 'SpriteElement', pos=(xc, top), dims=(NOW_G_HALO_W, h), just=(0, -1), z=0.44, alpha=1.0,
              texture=NOW_G_HALO_TEX, blend='Add').render(0),   # 2.09: out of star power (the plugin fades it out in SP)
            E('WoR_now_line', 'SpriteElement', pos=(xc, top), dims=(w * NOW_W_SCALE, h), just=(0, -1), z=0.5, texture=NOW_TEX[0],
              blend='Add').render(0),
            # 2.12c: WoR's needle, placed by the fit (SPIKE_NEEDLE: sprite top on the canvas, centre from the now line)
            E('WoR_spike_top', 'SpriteElement', pos=(xc + SPIKE_NEEDLE['dx']['down'], SPIKE_NEEDLE['top']['down'] - PITCH_Y0),
              dims=spike_dims(), just=(0, -1), z=SPIKE_Z, texture=SPIKE_TEX['down']).render(0),
            E('WoR_spike_bottom', 'SpriteElement', pos=(xc + SPIKE_NEEDLE['dx']['up'], SPIKE_NEEDLE['top']['up'] - PITCH_Y0),
              dims=spike_dims(), just=(0, -1), z=SPIKE_Z, texture=SPIKE_TEX['up']).render(0)]
    d = wor_mp._append_children(d, 'pitch_area', kids)
    # 2.10: the spinning star power star (the plugin turns it and fades it in with the flag)
    d = wor_mp._append_children(d, 'pitch_indicator', [E('WoR_sp_star', 'SpriteElement', pos=(0.0, 0.0),
                                                         dims=(STAR_SPR_DIMS, STAR_SPR_DIMS), just=(0, 0), anchor=(0, 0),
                                                         z=STAR_SPR_Z,   # at the container's centre, as fireball_bg
                                                         alpha=0.0, rgba=STAR_RGB + (255,), texture=STAR_SPR_TEX,
                                                         blend='Add').render(0)])
    # star power glow on the top line (the plugin fades it in while WoR_HUD_vocal_sp is set)
    # 2.12: WoR's (mock_vocal_wor_v3 E): the top glow and the one under the lyrics, short of the full width (see SP_GLOW_BOX)
    glows = [E(name, 'SpriteElement', pos=(bx[0] - x, bx[1] - CANVAS_Y0), dims=(bx[2] - bx[0], bx[3] - bx[1]),
               just=(-1, -1), z=2.5, alpha=0.0, texture=tex, blend='Add').render(0)
             for name, tex, bx in (('WoR_sp_glow_0', SP_GLOW_TEX, SP_GLOW_BOX), ('WoR_sp_glow_1', SP_LOW_TEX, SP_LOW_BOX))]
    # sung-note fill pool (1.92, user 2026-11-06: "fill the rectangles exactly where they're hit ... a separate logic"):
    # hidden sprites the plugin lays over the stretch of a note that crossed the now line while the singer was on
    # pitch. 1.93: in the root (1.92's in note_scale, created 0 wide, never drew), 1 wide at creation, above the
    # notes' window (z 1) and under the now line and comet (pitch_area, z 4)
    # (1.93 test 3: scaled by its length in x it draws over [pos - length, pos]: the plugin puts pos at the stretch's
    # right end; z 2.2 over the notes (z 2: at 1.5 the notes' dark inside covered it), under the SP glow bands (2.5))
    glows += [E(f'WoR_fill_{i}', 'SpriteElement', pos=(0.0, 0.0), dims=(1.0, PAINT_H), just=(-1, 0), z=2.2, alpha=0.0,
                rgba=PAINT_RGB + (255,), texture=FILL_TEX).render(0) for i in range(FILL_POOL)]
    # 2.16 (polish 4.9): the swell pieces (2.08-2.15: a trail per fill slot), Add just over the fills; (4.10) the star
    # power fills' rings over both, three per fill slot
    glows += [E(f'WoR_swell_{i}', 'SpriteElement', pos=(0.0, 0.0), dims=(1.0, PAINT_H), just=(-1, 0), z=2.21, alpha=0.0,
                rgba=PAINT_RGB + (255,), texture=SWELL_TEX[0], blend='Add').render(0) for i in range(SWELL_POOL)]
    glows += [E(f'WoR_ring_{i}_{"hlr"[k]}', 'SpriteElement', pos=(0.0, 0.0), dims=(1.0, PAINT_H), just=(-1, 0), z=RING_Z,
                alpha=0.0, rgba=RING_RGB + (255,), texture=RING_TEX[k]).render(0)
              for i in range(FILL_POOL) for k in range(3)]
    # 2.01 spoken bumps (hidden; the plugin lays them over the DE's spoken notes): above the lines (z 2), the fill above
    # the pieces, under the sung-note fills (2.2)
    for i in range(SPK_POOL):
        for k, name in enumerate(SPK_TEX):
            glows.append(E(f'WoR_spk_{i}_{"lmrf"[k]}', 'SpriteElement', pos=(0.0, 0.0), dims=spk_dims(k),
                           just=(-1, 0) if k == 3 else (-1, -1), z=2.05 if k < 3 else 2.08, alpha=0.0,
                           texture=name).render(0))
    # WoR's "Get Ready!" (hidden; WoR_HUD_vocal_get_ready shows it), centred on screen between the highway's lines
    glows.append(E('WoR_get_ready', 'SpriteElement', pos=(640.0 - x + GET_READY_NUDGE[0], (SP_GLOW_Y[0] + SP_GLOW_Y[1]) / 2 + GET_READY_NUDGE[1]), dims=GET_READY_DIMS,
                   just=(0, 0), z=3.0, alpha=0.0, texture=GET_READY_TEX).render(0))
    return wor_mp._append_children(d, 'root', glows)


def _root_child_count(d):
    """Number of children of the desc's root element (a prop path addresses a child by its index)."""
    import wor_versus as V
    a, b = V._element_bounds(d, 'root')
    blk = d[a:b]
    j = blk.index('[', blk.index('StructArray children'))
    sq = br = n = 0
    for k in range(j, len(blk)):
        ch = blk[k]
        sq += {'[': 1, ']': -1}.get(ch, 0)
        br += {'{': 1, '}': -1}.get(ch, 0)
        if sq == 0:
            break
        if sq == 1 and br == 0 and blk.startswith('StructHeader', k):
            n += 1
    return n


def _retarget_to_new_root_child(d, prop, lid):
    """Point prop's path at a child of root named lid that will be appended next (index = current child count)."""
    i = d.index(f'StructQBKey name = {prop}\n')
    a = d.rindex('StructArray path', 0, i)
    j = d.index('[', a)
    depth = 0
    for e in range(j, i):
        depth += {'[': 1, ']': -1}.get(d[e], 0)
        if depth == 0:
            break
    path = ('[\n\tStructHeader\n\t{\n\t\tStructQBKey validatelocalid = root\n\t}\n'
            f'\tStructHeader\n\t{{\n\t\tStructInt index = {_root_child_count(d)}\n\t\tStructQBKey validatelocalid = {lid}\n'
            '\t\tStructQBKey includeparentowned = false\n\t}\n]')
    return d[:j] + path + d[e + 1:]


def _rgba(blk, rgba, alpha):
    import re
    blk = re.sub(r'StructFloat alpha = \S+', f'StructFloat alpha = {alpha:.2f}', blk, count=1)
    return re.sub(r'(StructArray rgba\s*\{\s*ArrayInteger\s*\[)[^\]]*(\])',
                  lambda mm: mm.group(1) + '\n' + ''.join(f'\t{v}\n' for v in rgba) + mm.group(2), blk, count=1)


def _set_alpha(blk, alpha):
    import re
    blk, n = re.subn(r'StructFloat alpha = \S+', f'StructFloat alpha = {alpha:.2f}', blk, count=1)
    assert n == 1
    return blk


def _texture(blk, tex):
    import re
    blk, n = re.subn(r'StructQBKey texture = \S+', f'StructQBKey texture = {tex}', blk, count=1)
    assert n == 1
    return blk


def _outline(blk, x0, dy=0.0, tex=OUTLINE_TEX):
    """A highway line piece as WoR's: tex (OUTLINE_TEX), OUTLINE_W wide from root x x0, OUTLINE_DY + dy lower (2.12: dy
    = LINE_DY, the line onto WoR's)."""
    import re
    blk, n1 = re.subn(r'StructQBKey texture = \S+', f'StructQBKey texture = {tex}', blk, count=1)
    blk, n2 = re.subn(r'(StructFloatX2 dims\s*\{\s*Floats \[)[-\d.]+, ([-\d.]+)(\])',
                      lambda mm: f'{mm.group(1)}{OUTLINE_W:.5f}, {mm.group(2)}{mm.group(3)}', blk, count=1)
    blk, n3 = re.subn(r'(StructFloatX2 Pos\s*\{\s*Floats \[)[-\d.]+, ([-\d.]+)(\])',
                      lambda mm: f'{mm.group(1)}{x0:.5f}, {float(mm.group(2)) + OUTLINE_DY + dy:.5f}{mm.group(3)}', blk, count=1)
    assert n1 == n2 == n3 == 1, (n1, n2, n3)
    return blk


def _anchor_x(blk, ax):
    """the element's pos_anchor x (its first pos_anchor array)"""
    import re
    out, n = re.subn(r'(StructArray pos_anchor\s*\{\s*ArrayFloat\s*\[\s*)[-\d.]+', lambda m: f'{m.group(1)}{ax:.5f}', blk, count=1)
    assert n == 1
    return out


def _edit_first(d, lid, fn):
    """Apply fn to the props block of the first element named lid."""
    import re
    import desc_edit
    m = re.search(rf'StructQBKey local_id = {lid}\s*\n', d)
    a, b = desc_edit._block_bounds(d, m.start())
    return d[:a] + fn(d[a:b]) + d[b:]


def _band(blk, x0):
    """The lyric band (2.15, mock A): the DE's bg_middle (just (-1, 0), 30 tall) as one black strip from root x x0
    across the 1280 canvas, LYRIC_BAND_H tall, centred on LYRIC_BAND_Y (2.16: WoR's shading in LYRIC_BAND_TEX)."""
    import re
    blk, n0 = re.subn(r'StructQBKey texture = \S+', f'StructQBKey texture = {LYRIC_BAND_TEX}', blk, count=1)
    blk, n1 = re.subn(r'StructFloat alpha = \S+', f'StructFloat alpha = {LYRIC_BAND_A:.2f}', blk, count=1)
    blk, n2 = re.subn(r'(StructFloatX2 dims\s*\{\s*Floats \[)[-\d.]+, ([-\d.]+)(\])',
                      lambda mm: f'{mm.group(1)}1280.00, {mm.group(2)}{mm.group(3)}', blk, count=1)
    blk, n3 = re.subn(r'(StructFloatX2 Pos\s*\{\s*Floats \[)[-\d.]+, [-\d.]+(\])',
                      lambda mm: f'{mm.group(1)}{x0:.5f}, {LYRIC_BAND_Y:.5f}{mm.group(2)}', blk, count=1)
    blk, n4 = re.subn(r'(StructFloatX2 Scale\s*\{\s*Floats \[)[-\d.]+, [-\d.]+(\])',
                      lambda mm: f'{mm.group(1)}1.00000, {LYRIC_BAND_H / 30.0:.5f}{mm.group(2)}', blk, count=1)
    assert (n0, n1, n2, n3, n4) == (1, 1, 1, 1, 1), (n0, n1, n2, n3, n4)
    return blk


def edit_layout(config, d):
    """hud_1v: the score group at WoR's vocals spot instead of the WT+ solo rock meter; the v1 container's multiplier
    replaced by the WoR panel, with the health meter and star power strip next to it."""
    import desc_edit
    import wor_band
    import wor_mp
    if config in ('hud_1g1v', 'hud_2g1v', 'hud_3g1v'):          # the vocal highway at y 0 with more than one player
        return _panel_in_v1(d, dy=-430.0)
    if config != 'hud_1v':
        return d
    d = d.replace('StructString desc = "solo_play_rock_meter_ghwor"', f'StructString desc = "{wor_band.NAME}"', 1)
    d = desc_edit.set_elem(d, 'band_meter', pos=SCORE_POS, z=11.0)
    d = d.replace('StructString desc = "Band_vocal_multiplier"', f'StructString desc = "{MULT_NAME}"', 1)
    pos = (-V1_POS[0] - wor_mp.G_CAL[0] + PANEL_D[0], -V1_POS[1] - wor_mp.G_CAL[1] + PANEL_D[1])   # 2.12: + PANEL_D
    d = desc_edit.set_elem(d, 'player_meter', pos=pos, dims=(1280, 720))
    try:
        d = desc_edit.set_elem(d, 'player_meter', just=(-1, -1))
    except ValueError:
        pass                                 # no float just array: the WT+ instance is left / top already
    blocks = [E(child, 'descinterface', pos=pos, dims=(1280, 720), just=(-1, -1), z=SP_Z if name == SP_NAME else 2.0,
                desc=name).render(0)
              for child, name in (('BAND_top_meter', HEALTH_NAME), ('vocal_multiplier_star', SP_NAME))]
    return wor_mp._append_children(d, 'v1', blocks)
