"""WoR's star-earned burst, rebuilt natively from WoR's own script and textures (2026-12-02, user: the lifted burst's
"blow up" looked pixelated, "should we fix ours to completely recreate WOR (investigate WOR files if necessary)";
docs/mocks/mock_star_burst_native_v1.png approved: "Build all four").

WoR's son_of_HUD_animate_star_meter_flames (ghwor-extract dec\\guitar_events.txt): wait 0.3 s, then in the star's
Parent_Cont two Mat_Meter_Wibble_Glow sprites (SB_Tubeglow02, rgba 255,200,64, dims 228 / 128, z 12 / 13, alpha 0) and
three create2dparticlesystem: lnzflare02 (LNZFlare; destroyed after 0.1 s), Spark01 (z 11) and Spark01 streaks (z -1);
after 0.1 s the glows go to alpha 1 over 0.1 s, after 0.1 s more to 0 over 0.3 s; 0.3 s later all is destroyed.

Here, in our star_flame container (WoR_HUD_star_burst, run by the plugin's swap of Star_Meter_Sparks01, 1.87; the band
goes through it too):
  - the two Spark01 systems are the DE's own create2dparticlesystem with its sys_Particle_Spark01 material (hud_sh.pak,
    used by the DE's own HUD scripts) and WoR's exact parameters, sizes / radii / speeds times K (our star / WoR's);
  - the glows are Add sprites on WoR's SB_Tubeglow02 (basic_gems e729574d; the DE has no Mat_Meter_Wibble_Glow);
  - the lens-flare burst (its material is only in a non-gameplay pak) is FLARE_FRAMES x FLARE_PER_FRAME sprites on WoR's
    LNZFlare (03211f3e), each animated over its 0.1 s life as WoR's particles: scale 0.25 -> 1, rgba 255,255,128 ->
    255,128,0, alpha 1 -> 0, outward from a radius-6 ring (velocity 12.1 read per frame at 60 fps, friction 0,24 as
    acceleration: the reading tuned against the footage in the mock); their directions and spins are fixed (seeded).
z: WoR's + Z_OFFSET (the lifted burst's 13.5 for WoR's 12: over our star number)."""
import math
import os
import random

import paths

K = 1.2                         # our star rim (106 x 100 capture px) / WoR's (86 x 84): container units per WoR unit
CENTRE = (65.3, 67.0)           # our star rim centre in star_flame (its (64, 64) is the star element's centre; + nudge)
DELAY = 0.3                     # WoR waits 0.3 s after the count changes
Z_OFFSET = 1.5
GLOW_TEX, FLARE_TEX = 'WoR_HUD_sb_glow', 'WoR_HUD_sb_flare'
TEXTURES = {GLOW_TEX: ('basic_gems_png', 'e729574d.png'),     # SB_Tubeglow02, 64 px
            FLARE_TEX: ('basic_gems_png', '03211f3e.png')}    # LNZFlare, 128 px
GLOW_RGBA = (255, 200, 64, 255)
GLOWS = (('WoR_HUD_sb_glow01', 228.0, 12.0), ('WoR_HUD_sb_glow02', 128.0, 13.0))
SPARK_MAT = 'sys_Particle_Spark01_sys_Particle_Spark01'
# WoR's two Spark01 calls (id, z, start / end colour, start / end scale, angle spread, rotation, emit start radius,
# emit radius, rate, velocity, friction, time)
SPARKS = (
    dict(id='WoR_HUD_sb_fx02', z=11.0, c0=(255, 200, 0, 255), c1=(255, 255, 255, 0), s0=(0.5, 0.5), s1=(1.5, 1.5),
         spread=360.0, rot=(0.0, 360.0), r0=10.0, r=0.5, rate=0.0049999, v=4.0, fr=(-3.009999990463257, 12.0), time=0.25),
    dict(id='WoR_HUD_sb_fx03', z=-1.0, c0=(255, 255, 255, 255), c1=(0, 0, 0, 255), s0=(1.5, 1.5), s1=(5.5, 0.15),
         spread=360.0, rot=(0.0, 360.0), r0=10.0, r=0.5, rate=0.0099999, v=4.0, fr=(0.0, 0.0), time=0.15),
)
# lnzflare02: start 255,255,128,255 -> end 255,128,0,0; scale 0.25 -> 1; rotation -180..360; radius 6; velocity 12.1;
# friction 0,24; time 0.1; emitting for 0.1 s at one per 0.0015 s (~66): here 6 frames x 8 sprites
FLARE_FRAMES, FLARE_PER_FRAME, FLARE_LIFE, FLARE_Z = 6, 8, 0.1, 12.0
FLARE_C0, FLARE_C1 = (255, 255, 128), (255, 128, 0)
FLARE_S0, FLARE_S1, FLARE_PX = 0.25, 1.0, 128.0
FLARE_R0, FLARE_V, FLARE_FR, FLARE_ROT = 6.0, 12.1, (0.0, 24.0), (-180.0, 360.0)
FLARE_CONT = 'WoR_HUD_sb_flares'


def textures():
    """[(texture name, WoR png)] for the UI pak."""
    return [(n, paths.wor(*p)) for n, p in TEXTURES.items()]


def flare_paths():
    """per flare sprite: start pos, end pos, end rot_angle (container units / degrees), fixed by a seed"""
    rnd = random.Random(2026)
    out = []
    for _ in range(FLARE_FRAMES * FLARE_PER_FRAME):
        th, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, 2 * math.pi)
        p0 = (CENTRE[0] + math.cos(th) * FLARE_R0 * K, CENTRE[1] + math.sin(th) * FLARE_R0 * K)
        t = FLARE_LIFE
        travel = FLARE_V * 60.0 * t * K
        drop = [0.5 * a * 60.0 * t * t * K for a in FLARE_FR]
        p1 = (p0[0] + math.cos(d) * travel + drop[0], p0[1] + math.sin(d) * travel + drop[1])
        out.append((p0, p1, rnd.uniform(*FLARE_ROT) * t))
    return out


def _v2(p):
    return f'%vec2({p[0]:.3f},{p[1]:.3f})'


def _rgba(c):
    return ':a{' + ''.join(f'%i({v})' for v in c) + ':a}'


def _wait(s):
    return f'\t\t:i $wait$%f({s:.3f})$seconds$\n'


def script():
    fl = flare_paths()
    p0s = ':a{' + ''.join(_v2(p0) for p0, _, _ in fl) + ':a}'
    p1s = ':a{' + ''.join(_v2(p1) for _, p1, _ in fl) + ':a}'
    rots = ':a{' + ''.join(f'%f({r:.3f})' for _, _, r in fl) + ':a}'
    c = _v2(CENTRE)
    s = ['Script WoR_HUD_star_burst [\n',
         '\t:i if $[4c1beb8d]$$value$ = $WoR_HUD_sixth_star$\n',
         _wait(DELAY),
         '\t\t:i if NOT $ScreenElementExists$$id$ = %GLOBAL%$parent$\n\t\t\t:i return\n\t\t:i endif\n']
    # a burst still running (two stars close together): cleared first, as WoR destroys its glows
    for gid, _, _ in GLOWS:
        s.append(f'\t\t:i if $ScreenElementExists$${{StructQBKey id = {gid}}}$\n'
                 f'\t\t\t:i $DestroyScreenElement$${{StructQBKey id = {gid}}}$\n\t\t:i endif\n')
    s.append(f'\t\t:i if $ScreenElementExists$${{StructQBKey id = {FLARE_CONT}}}$\n'
             f'\t\t\t:i $DestroyScreenElement$${{StructQBKey id = {FLARE_CONT}}}$\n\t\t:i endif\n')
    for p in SPARKS:
        s.append(f'\t\t:i $destroy2dparticlesystem$$id$ = ${p["id"]}$\n')
    for gid, dims, z in GLOWS:
        s.append(f'\t\t:i $CreateScreenElement$:s{{$type$ = $SpriteElement$$id$ = ${gid}$$parent$ = %GLOBAL%$parent$'
                 f'$texture$ = ${GLOW_TEX}$$blend$ = $add$$rgba$ = {_rgba(GLOW_RGBA)}$alpha$ = %f(0.0)'
                 f'$dims$ = %vec2({dims * K:.2f},{dims * K:.2f})$Pos$ = {c}$just$ = :a{{$center$$center$:a}}'
                 f'$z_priority$ = %f({z + Z_OFFSET:.2f}):s}}\n')
    for p in SPARKS:
        s.append(f'\t\t:i if NOT $ObjectExists$$id$ = ${p["id"]}$\n'
                 '\t\t\t:i $create2dparticlesystem$:s{\n'
                 f'\t\t\t\t:i $id$ = ${p["id"]}$\n'
                 f'\t\t\t\t:i $Pos$ = {c}\n'
                 f'\t\t\t\t:i $z_priority$ = %f({p["z"] + Z_OFFSET:.2f})\n'
                 f'\t\t\t\t:i $material$ = ${SPARK_MAT}$\n'
                 '\t\t\t\t:i $parent$ = %GLOBAL%$parent$\n'
                 f'\t\t\t\t:i $start_color$ = {_rgba(p["c0"])}\n'
                 f'\t\t\t\t:i $end_color$ = {_rgba(p["c1"])}\n'
                 f'\t\t\t\t:i $start_scale$ = {_v2((p["s0"][0] * K, p["s0"][1] * K))}\n'
                 f'\t\t\t\t:i $end_scale$ = {_v2((p["s1"][0] * K, p["s1"][1] * K))}\n'
                 f'\t\t\t\t:i $start_angle_spread$ = %f({p["spread"]:.1f})\n'
                 f'\t\t\t\t:i $min_rotation$ = %f({p["rot"][0]:.1f})\n'
                 f'\t\t\t\t:i $max_rotation$ = %f({p["rot"][1]:.1f})\n'
                 f'\t\t\t\t:i $emit_start_radius$ = %f({p["r0"] * K:.3f})\n'
                 f'\t\t\t\t:i $emit_radius$ = %f({p["r"] * K:.3f})\n'
                 f'\t\t\t\t:i $emit_rate$ = %f({p["rate"]:.7f})\n'
                 '\t\t\t\t:i $emit_dir$ = %f(0.0)\n'
                 '\t\t\t\t:i $emit_spread$ = %f(360.0)\n'
                 f'\t\t\t\t:i $velocity$ = %f({p["v"] * K:.3f})\n'
                 f'\t\t\t\t:i $friction$ = {_v2((p["fr"][0] * K, p["fr"][1] * K))}\n'
                 f'\t\t\t\t:i $time$ = %f({p["time"]:.3f})\n'
                 '\t\t\t:i :s}\n'
                 '\t\t:i endif\n')
    # the flare burst: FLARE_PER_FRAME sprites a frame for FLARE_FRAMES frames, each fading over FLARE_LIFE
    s.append(f'\t\t:i $CreateScreenElement$:s{{$type$ = $ContainerElement$$id$ = ${FLARE_CONT}$$parent$ = %GLOBAL%$parent$'
             '$Pos$ = %vec2(0.0,0.0)$dims$ = %vec2(4.0,4.0)$just$ = :a{$left$$top$:a}'
             f'$z_priority$ = %f({FLARE_Z + Z_OFFSET:.2f}):s}}\n')
    s.append(f'\t\t:i $WoR_p0$ = {p0s}\n\t\t:i $WoR_p1$ = {p1s}\n\t\t:i $WoR_r1$ = {rots}\n'
             '\t\t:i $WoR_i$ = %i(0)\n'
             '\t\t:i while \n'
             '\t\t\t:i while \n'
             f'\t\t\t\t:i $CreateScreenElement$:s{{$type$ = $SpriteElement$$parent$ = ${FLARE_CONT}$$texture$ = ${FLARE_TEX}$'
             f'$blend$ = $add$$just$ = :a{{$center$$center$:a}}$dims$ = %vec2({FLARE_PX:.1f},{FLARE_PX:.1f})'
             '$Pos$ = (%GLOBAL%$WoR_p0$:a{%GLOBAL%$WoR_i$:a})'
             f'$Scale$ = %vec2({FLARE_S0 * K:.3f},{FLARE_S0 * K:.3f})$rgba$ = {_rgba(FLARE_C0 + (255,))}'
             f'$z_priority$ = %f({FLARE_Z + Z_OFFSET:.2f}):s}}\n'
             '\t\t\t\t:i %GLOBAL%$id$.$se_setprops$$Pos$ = (%GLOBAL%$WoR_p1$:a{%GLOBAL%$WoR_i$:a})'
             f'$Scale$ = %vec2({FLARE_S1 * K:.3f},{FLARE_S1 * K:.3f})$rot_angle$ = (%GLOBAL%$WoR_r1$:a{{%GLOBAL%$WoR_i$:a}})'
             f'$rgba$ = {_rgba(FLARE_C1 + (255,))}$alpha$ = %f(0.0)$time$ = %f({FLARE_LIFE:.3f})\n'
             '\t\t\t\t:i %GLOBAL%$WoR_i$ = (%GLOBAL%$WoR_i$ + %i(1))\n'
             f'\t\t\t:i loop_to %i({FLARE_PER_FRAME})\n'
             '\t\t\t:i $wait$${\n\t\t\t\tStructInt 1\n\t\t\t\tStructQBKey gameframe\n\t\t\t}$\n'
             f'\t\t:i loop_to %i({FLARE_FRAMES})\n')
    # WoR: glows up over 0.1 s, then down over 0.3 s; everything gone 0.3 s later (the particles finish first)
    for gid, _, _ in GLOWS:
        s.append(f'\t\t:i if $ScreenElementExists$${{StructQBKey id = {gid}}}$\n'
                 f'\t\t\t:i ${gid}$.$se_setprops$$alpha$ = %f(1.0)$time$ = %f(0.1)\n\t\t:i endif\n')
    s.append(_wait(0.1))
    for gid, _, _ in GLOWS:
        s.append(f'\t\t:i if $ScreenElementExists$${{StructQBKey id = {gid}}}$\n'
                 f'\t\t\t:i ${gid}$.$se_setprops$$alpha$ = %f(0.0)$time$ = %f(0.3)\n\t\t:i endif\n')
    s.append(_wait(0.1))
    s.append(f'\t\t:i if $ScreenElementExists$${{StructQBKey id = {FLARE_CONT}}}$\n'
             f'\t\t\t:i $DestroyScreenElement$${{StructQBKey id = {FLARE_CONT}}}$\n\t\t:i endif\n')
    s.append(_wait(0.2))
    for gid, _, _ in GLOWS:
        s.append(f'\t\t:i if $ScreenElementExists$${{StructQBKey id = {gid}}}$\n'
                 f'\t\t\t:i $DestroyScreenElement$${{StructQBKey id = {gid}}}$\n\t\t:i endif\n')
    for p in SPARKS:
        s.append(f'\t\t:i $destroy2dparticlesystem$$id$ = ${p["id"]}$$kill_when_empty$\n')
    s.append('\t:i else \n'
             '\t\t:i $WoR_HUD_star_burst_orig$ isNull\n'
             '\t:i endif\n'
             '\t:i endfunction\n]\n\n'
             'Script WoR_HUD_star_burst_orig [\n'
             '\t:i $printf$%s("WoR_HUD: star burst placeholder ran, plugin swap missing")\n'
             '\t:i endfunction\n]\n')
    return ''.join(s)
