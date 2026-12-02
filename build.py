"""Builds the GH5 / WoR HUD mods from sources. Never launches the game.

Inputs (read fresh every build, so the mod always matches the installed DE; locations in tools/paths.py):
  - DE theme table 0x8ef7f1be and HUD menu choices 0x1f644846 (tb.pak.xen)
  - World Tour+ theme pak (hud_ghwt_withtime.pak.xen): its descs are the template for the other player configs
  - WoR / GH3:WoR textures and the WoR numeral font, extracted from the user's own copies

Output (build/):
  WoR_HUD/  Mod.ini, WoR_HUD.qb.xen (theme without in-play messages + darker highway metal), hud_ghwor.pak.xen
            (theme pak), gems_ghwor_hud.pak.xen (border)
--package: ONE drop-in zip (mod, paks, HUD fixes plugin + ASI loader, ReShade + GHWoR preset + background-only add-on)
usage: python build.py [--install] [--package]
"""
import atexit, hashlib, json, os, re, shutil, subprocess, sys, tempfile
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import desc_edit, paths, texdict, wor_1g, wor_art, wor_font, wor_menu_music, wor_menus, wor_band, wor_battle, wor_karaoke, wor_modes, wor_mp, wor_star_burst, wor_ui, wor_versus, wor_vocals, wor_yourock  # noqa: E402

ROOT = paths.REPO
TOOLS, SDK, GAME, WOR_PNG, WOR_UI_PNG = paths.GH_TOOLS, paths.SDK, paths.GAME, paths.WOR_PNG, paths.WOR_UI_PNG
MOD_NAME = 'WoR_HUD'
PAK_NAME = 'hud_ghwor'
VERSION = '0.51'
BGFX_ADDON = os.path.join(ROOT, 'addon', 'build', 'ghwt_bgfx.addon32')   # option 2 (ReShade add-on, addon/build.bat)
GH5_GRADE = os.path.join(ROOT, 'addon', 'shaders', 'GH5_Grade.fx')
ULTRAWIDE_DIR = os.path.join(ROOT, '..', 'ghwtde-ultrawide-fix')   # GHWT:DE Ultrawide Fix 1.2 (its build.bat)
RESHADE_DIR = os.path.join(ROOT, 'extras', 'reshade')                    # vendored shaders, preset, ReShade.ini
OUT = os.path.join(ROOT, 'build', MOD_NAME)

# Player configurations a theme maps to layouts; WT+ provides descs for all of these except hud_2v.
CONFIGS = ['hud_1g', 'hud_2g', 'hud_1v', 'hud_1g1v', 'hud_2g1v', 'hud_3g1v']
# WT+ descs copied into the mod (renamed *_ghwtwithtime -> *_ghwor).
# hud_1g is generated from scratch as WoR's own 1-player layout (tools/wor_1g.py).
WTPLUS_DESCS = [c + '_ghwtwithtime' for c in CONFIGS if c != 'hud_1g'] + ['band_meter_ghwtwithtime', 'solo_play_rock_meter_ghwtwithtime']

# Texture plan: WT+ private textures get mod-owned ids (so they never collide with the WT+ pak's own),
# and may be replaced by WoR art. Source is ('wtplus', <img file>) or ('wor', <png name>).
TEXTURES = {
    '0x3af04b64': ('WoR_HUD_score_box', ('wor', 'band_HUD_star_score_meter')),   # score housing -> WoR star/score meter
    '0x6a16aa24': ('WoR_HUD_band_meter_box', ('wtplus', '0x6a16aa24')),
    'c4a63787': ('WoR_HUD_glow_dot', ('wtplus', '0xc4a63787')),
}


# Extra WoR textures used by restyled elements (no WT+ counterpart): id -> WoR png.
EXTRA_TEXTURES = {
    'WoR_HUD_rm_base': 'RM_Base',            # rock meter tube (64x256, slanted)
    'WoR_HUD_rm_green': 'RM_Green_Glow01',   # LED glow, top section
    'WoR_HUD_rm_yellow': 'RM_Yellow_Glow01', # LED glow, middle section
    'WoR_HUD_rm_red': 'RM_RED_Glow01',       # LED glow, bottom section
    'WoR_HUD_rm_cap': 'Sidebar_Base_cap',    # tube end cap
}

# v0.5 restyle of the solo rock meter desc (meter_container coordinates; the DE drives these elements through
# the desc's props table, so local_ids and nesting are kept). Score -> WoR star/score bar; rock meter -> WoR
# tube with the zone LEDs the DE already toggles (red 0-0.67, yellow 0.67-1.33, green 1.33-2.0).
# Hidden elements point at a fully transparent texture: texture 0x00000000 does NOT hide a sprite, the engine draws
# it as a plain white quad (seen in game in v0.5). Alpha can't be used because the DE drives some of these alphas.
NONE = 'WoR_HUD_blank'
TUBE = dict(dims=(64, 256), just=(0, 1), pos=(2, 113), scale=(0.62, 0.62))
ROCK_METER_EDITS = {
    'band_HUD_meter_body': dict(dims=(512, 128), scale=(0.55, 0.55)),          # texture -> WoR score bar via TEXTURES
    '0x24a05cbc': dict(pos=(120, 80)),                                          # song-time track, into the groove
    '0x40cc99b8': dict(pos=(120, 80)),                                          # song-time fill
    'Score': dict(pos=(176, 87), scale=(0.6, 0.6)),
    'lights_bg': dict(texture='WoR_HUD_rm_base', z=14, **TUBE),
    'green_light': dict(texture='WoR_HUD_rm_green', z=15, blend='Add', **TUBE),
    'yellow_light': dict(texture='WoR_HUD_rm_yellow', z=15, blend='Add', **TUBE),
    'red_light': dict(texture='WoR_HUD_rm_red', z=15, blend='Add', **TUBE),
    'Body': dict(texture='WoR_HUD_rm_cap', z=17, dims=(64, 64), just=(0, 1), pos=(2, 113), scale=(0.62, 0.62)),
    'glow': dict(texture=NONE),
    'band_HUD_meter_outer_glow': dict(texture=NONE),
    'multiplier': dict(texture=NONE),
    'Needle': dict(texture=NONE),            # WoR sliding needle comes in the next step
    'HUD_meter_green_bg': dict(texture=NONE),
    'HUD_meter_yellow_bg': dict(texture=NONE),
    'HUD_meter_red_bg': dict(texture=NONE),
}


def blank_png(w, h):
    """A fully transparent RGBA PNG (the 'hidden' texture)."""
    import struct, zlib
    def chunk(t, data):
        return struct.pack('>I', len(data)) + t + data + struct.pack('>I', zlib.crc32(t + data) & 0xffffffff)
    raw = b''.join(b'\0' + b'\0' * 4 * w for _ in range(h))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))


def supersample(path, k):
    """Resample a PNG to k x its size in place (Lanczos on premultiplied colour: no dark fringes at the alpha edge)."""
    import numpy as np
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im).astype(np.float32) / 255.0
    pm = Image.fromarray((np.dstack([a[..., :3] * a[..., 3:4], a[..., 3:4]]) * 255.0).round().astype(np.uint8))
    big = np.asarray(pm.resize((im.width * k, im.height * k), Image.LANCZOS)).astype(np.float32) / 255.0
    al = big[..., 3:4]
    rgb = np.where(al > 1e-4, big[..., :3] / np.maximum(al, 1e-4), 0.0)
    Image.fromarray((np.dstack([rgb, al]).clip(0, 1) * 255.0).round().astype(np.uint8)).save(path)


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f'{cmd}: {r.stdout}{r.stderr}')
    return r.stdout


def sdk(*args, cwd):
    return run(['node', SDK, *args], cwd)


def qbkey(s):
    return run(['node', '-e', f"console.log((require('./SDKCode/QBKey.js')('{s}')>>>0).toString(16).padStart(8,'0'))"], os.path.dirname(SDK)).strip()


def block(text, header):
    """'<header> { ... }' by brace matching."""
    i = text.index(header)
    j = text.index('{', i)
    depth = 0
    for k in range(j, len(text)):
        depth += {'{': 1, '}': -1}.get(text[k], 0)
        if depth == 0:
            return text[i:k + 1]
    raise ValueError(header)


def extract_decompile(pak, work, only=None):
    """Extract a pak and decompile its .qb.xen files (or just `only`); returns {qb file name: text}."""
    ex = os.path.join(work, os.path.basename(pak).split('.')[0])
    sdk('extract', pak, ex, cwd=os.path.dirname(SDK))
    texts = {}
    for root, _, files in os.walk(ex):
        qbs = [f for f in files if f.endswith('.qb.xen') and (only is None or f in only)]
        if qbs:
            sdk('decompile', *qbs, cwd=root)
            for f in qbs:
                txt = os.path.join(root, f[:-7] + '.txt')
                if os.path.exists(txt):
                    texts[os.path.relpath(os.path.join(root, f), ex)] = open(txt, encoding='utf-8', errors='replace').read()
    return ex, texts


def main():
    work = tempfile.mkdtemp(prefix='worhud_build_')
    atexit.register(shutil.rmtree, work, True)   # extracted paks: ~100 MB a build (476 left over filled C: once)
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    # ---- DE sources
    _, tb = extract_decompile(os.path.join(GAME, 'DATA', 'PAK', 'tb.pak.xen'), work,
                              only={'0x29ebe78e.qb.xen', '0xbb76de6b.qb.xen', 'vocals_highway_fx.qb.xen', 'vocals.qb.xen',
                                    'guitar_starpower.qb.xen'})
    vocals_fx = next(v for k, v in tb.items() if k.endswith('vocals_highway_fx.qb.xen'))
    sp_fx, sp_fx_de = sp_highway_fx_script(next(v for k, v in tb.items() if k.endswith('guitar_starpower.qb.xen')))
    vocals_qb = next(v for k, v in tb.items() if os.path.normpath(k) == os.path.normpath('scripts/guitar/vocals.qb.xen'))
    themes = block(tb['0x29ebe78e.qb.xen'], 'SectionStruct 0x8ef7f1be')
    choices = block(tb['0xbb76de6b.qb.xen'], 'SectionArray 0x1f644846')
    wtp_dir, wtp = extract_decompile(os.path.join(GAME, 'DATA', 'PAK', 'hud_ghwt_withtime.pak.xen'), work)
    _, ui_wtde = extract_decompile(os.path.join(GAME, 'DATA', 'PAK', 'ui_shared_wtde.pak.xen'), work,
                                   only={v[1] for v in wor_menus.DLG.values()})
    _, vh = extract_decompile(os.path.join(GAME, 'DATA', 'PAK', 'hud_vh.pak.xen'), work, only={'0x2fdc39e1.qb.xen'})
    _, hsa = extract_decompile(os.path.join(GAME, 'DATA', 'PAK', 'hud_shared_assets.pak.xen'), work)
    vocal_hw = next(t for t in hsa.values() if 'SectionStruct 0x196b50e4' in t)   # the DE's vocals_highway_wtde

    # ---- descs: copy WT+ descs, rename to *_ghwor, retarget textures
    desc_by_key = {}
    for text in wtp.values():
        m = re.search(r'SectionStruct (\S+)\s*\{\s*StructHeader\s*\{\s*StructInt descversion', text)
        if m:
            desc_by_key[m.group(1).replace('0x', '').zfill(8)] = block(text, 'SectionStruct ' + m.group(1))
    descs = []
    for name in WTPLUS_DESCS:
        key = qbkey('uidesc_' + name)
        if key not in desc_by_key:
            raise RuntimeError(f'WT+ pak has no desc {name} ({key})')
        d = desc_by_key[key]
        new = 'uidesc_' + name.replace('_ghwtwithtime', '_ghwor')
        # Rename only the name token: the compiler needs whitespace between the name and '{' (without it the
        # whole section is mis-parsed: no header, garbage descversion).
        d = re.sub(r'^SectionStruct \S+?(\s*)\{', lambda m: f'SectionStruct {new}\n{{', d, count=1)
        d = re.sub(r'StructQBKey name = \S+', f'StructQBKey name = {new}', d, count=1)
        for other in WTPLUS_DESCS:  # references to sibling descs inside the pak
            d = d.replace(f'"{other}"', f'"{other.replace("_ghwtwithtime", "_ghwor")}"')
        for old, (new_id, _) in TEXTURES.items():
            d = re.sub(rf'texture = {re.escape(old)}\b', f'texture = {new_id}', d)
        d = wor_versus.edit_layout(name.replace('_ghwtwithtime', ''), d)     # versus meter: ours / hidden
        d = wor_band.edit_layout(name.replace('_ghwtwithtime', ''), d)       # band meter: the quickplay score group
        d = wor_vocals.edit_layout(name.replace('_ghwtwithtime', ''), d)     # vocals: WoR's meter panel + score spot
        if name == 'solo_play_rock_meter_ghwtwithtime':
            for local_id, changes in ROCK_METER_EDITS.items():
                d = desc_edit.set_elem(d, local_id, **changes)
        descs.append(d)
    descs += wor_1g.all_descs()
    descs.append(wor_versus.versus_desc())        # face-off / pro face-off: WoR versus meter (tools/wor_versus.py)
    descs += wor_mp.descs()
    descs += wor_band.descs()                     # band layouts: the quickplay score group + WoR's band bulb
    descs += wor_vocals.descs()                   # vocalist: WoR's meter panel (health, multiplier, star power)
    descs.append(wor_vocals.vocal_highway_desc(vocal_hw))   # vocal highway at WoR's height                       # 2-highway layouts: per-player SP tube, rock tube, multiplier
    descs.append(wor_battle.gamertag_desc(next(v for k, v in vh.items() if k.endswith('0x2fdc39e1.qb.xen'))))

    # ---- layouts and theme row
    layouts = [f'SectionStruct WoR_HUD_layout_{c[4:]}\n{{\n\tStructHeader\n\t{{\n\t\tStructQBKey hud_version = nxgui\n'
               f'\t\tStructString desc_interface = "{c}_ghwor"\n\t}}\n}}' for c in CONFIGS]
    wt = block(themes, 'StructStruct 0x90737ab7')
    wor = wt.replace('StructStruct 0x90737ab7', 'StructStruct ghwor', 1)
    # Textures must come from a theme pak: HUD sprites can't see image-handler textures (separate asset context).
    wor = re.sub(r'StructString pak = "[^"]*"', f'StructString pak = "{PAK_NAME}"', wor, count=1)
    assert f'"{PAK_NAME}"' in wor
    # WoR mechanics the DE already implements, switched on by theme flags: the sliding side meter (d38da2b2) and
    # the star meter (d5045305); and this theme's multiplier images (normal f8885a0f, star power d99b7552).
    extra = '\t\t\t\tStructInt d38da2b2 = 1\n\t\t\t\tStructInt d5045305 = 1\n'
    # 882f22a1: the DE's danger blinker (flashes the side meter's red light below 1/3 rock)
    extra += '\t\t\t\tStructInt 0x882f22a1 = 1\n'
    # our own flag: the side meter (rock needle) also runs in single-player career (CAREER_METER_SCRIPT)
    extra += '\t\t\t\tStructInt WoR_HUD_career_meter = 1\n'
    # our own flag: WoR's highway star power effect runs with this theme (SP_HIGHWAY_SCRIPTS)
    extra += '\t\t\t\tStructInt WoR_HUD_sp_highway = 1\n'
    # our own flag: WoR's 6th star at 100% notes in quickplay (SIXTH_STAR_SCRIPT)
    extra += '\t\t\t\tStructInt WoR_HUD_sixth_star = 1\n'
    # cd149bb0: the DE's highway_streak_glow returns at once with this theme flag, so band play gets no orange neon
    # sidebars (Sidebar_NSGLOW_left/right): the highways look like singleplayer (user 2026-10-22, bot captures)
    extra += '\t\t\t\tStructInt 0xcd149bb0 = 1\n'
    # WoR highway border: the DE's sidebar sprite width x sidebar_x_scale, offset outwards
    sx_, off_ = wor_1g.BORDER_X_SCALE, wor_1g.BORDER_OFFSET
    extra += (f'\t\t\t\tStructFloat sidebar_x_scale = {sx_}\n'
              f'\t\t\t\tStructFloatX2 0x3dacb46b\n\t\t\t\t{{\n\t\t\t\t\tFloats [{-off_:.5f}, {wor_1g.BORDER_DY:.5f}]\n\t\t\t\t}}\n'
              f'\t\t\t\tStructFloatX2 0x4dd26977\n\t\t\t\t{{\n\t\t\t\t\tFloats [{off_:.5f}, {wor_1g.BORDER_DY:.5f}]\n\t\t\t\t}}\n')
    # in-play message font (note streaks, Hot Start, band streaks, drum fills, fail hint; DE default
    # fontgrid_text_a6): stock themes set d5927557 and bf72b22c to their own font. The copied WT+ row already has
    # bf72b22c, so it is replaced, not duplicated.
    wor, n = re.subn(r'StructQBKey bf72b22c = \S+', f'StructQBKey bf72b22c = {wor_1g.MSG_FONT}', wor)
    if not n:
        extra += f'\t\t\t\tStructQBKey bf72b22c = {wor_1g.MSG_FONT}\n'
    extra += f'\t\t\t\tStructQBKey 0x18f90ff6 = {wor_1g.BORDER_TEX_NAME}\n'   # theme border texture
    assert 'd5927557' not in wor
    extra += f'\t\t\t\tStructQBKey d5927557 = {wor_1g.MSG_FONT}\n'
    for key, lst in (('f8885a0f', wor_1g.MULT_NORMAL), ('d99b7552', wor_1g.MULT_SP)):
        extra += (f'\t\t\t\tStructArray {key}\n\t\t\t\t{{\n\t\t\t\t\tArrayQBKey\n\t\t\t\t\t[\n'
                  + ''.join(f'\t\t\t\t\t\t{t[0]}\n' for t in lst) + '\t\t\t\t\t]\n\t\t\t\t}\n')
    extra += wor_battle.theme_extra()        # battle: WoR layout, WoR name plates (tools/wor_battle.py)
    extra += wor_vocals.theme_extra()        # vocalist multiplier images (tools/wor_vocals.py)
    wor, n = re.subn(r'StructString 0x3fb45eb1 = "[^"]*"', f'StructString 0x3fb45eb1 = "{wor_vocals.VH_NAME}"', wor)
    assert n == 1, 'theme row: no vocal highway desc field'
    # 2.04: the phrase grade list without the phrase-end burst (tools/wor_vocals.py phrase_qualities)
    wor, n = re.subn(r'StructQBKey 0x2b2e42e6 = \S+', f'StructQBKey 0x2b2e42e6 = {wor_vocals.PHRASE_LIST}', wor)
    assert n == 1, 'theme row: no phrase quality list field'
    wor, n = re.subn(r'StructQBKey vocal_lyric_font = \S+', f'StructQBKey vocal_lyric_font = {wor_vocals.LYRIC_FONT}', wor)
    if not n:
        extra += f'\t\t\t\tStructQBKey vocal_lyric_font = {wor_vocals.LYRIC_FONT}\n'
    extra += wor_modes.theme_extra()         # multiplayer modes: no messages above the highway (tools/wor_modes.py)
    k = wor.rindex('}', 0, wor.rindex('}'))
    wor = wor[:k] + extra + '\t\t\t' + wor[k:]
    for c in CONFIGS:
        wor = re.sub(rf'StructQBKey {c} = \S+', f'StructQBKey {c} = WoR_HUD_layout_{c[4:]}', wor)
    k = themes.rindex('}', 0, themes.rindex('}'))
    themes2 = (themes[:k] + '\t' + wor + '\n\t' + themes[k:]).replace('SectionStruct 0x8ef7f1be', 'SectionStruct WoR_HUD_themes', 1)
    entry = ('\t\tStructHeader\n\t\t{\n\t\t\tStructString Title = "Guitar Hero: Warriors of Rock"\n'
             '\t\t\tStructQBKey value = ghwor\n\t\t\tStructString value_string = "ghwor"\n\t\t}\n\t')
    k = choices.rindex(']')
    choices2 = (choices[:k] + entry + choices[k:]).replace('SectionArray 0x1f644846', 'SectionArray WoR_HUD_choices', 1)

    # ---- textures -> the theme pak (entry id = checksum of the texture name, like the stock theme paks)
    pak_src = os.path.join(ROOT, 'build', 'pak_src', PAK_NAME)
    if os.path.exists(pak_src):
        shutil.rmtree(pak_src)
    os.makedirs(pak_src)
    # Every texture is an EXTRACTED game texture (copied, or cropped for the multiplier strips); sources are recorded
    # in build/texture_sources.json and verified by the offline tests. The only exception is the fully transparent
    # placeholder used to hide sprites the DE drives but WoR doesn't show.
    pngs, sources = [], {}
    ui_pngs = []                                   # textures for the UI pak (build_ui_pak)

    def ship(name, src, box=None, size=None, flip=False):
        p = os.path.join(work, name + '.png')
        if box:
            wor_art.crop_to(src, p, box, size, flip)
        elif flip:
            wor_art.flip_h(src, p)
        else:
            shutil.copy(src, p)
        if name in wor_1g.ART_EDITS:            # our edits of WoR art (wor_1g.ART_EDITS)
            wor_1g.ART_EDITS[name](p)
        pngs.append(p)
        sources[name] = {'src': src, 'box': box, 'flip': flip, **({'edit': name} if name in wor_1g.ART_EDITS else {})}

    for old, (new_id, (kind, src)) in TEXTURES.items():
        if kind == 'wtplus':
            shutil.copy(os.path.join(wtp_dir, src + '.img.xen'), os.path.join(pak_src, new_id + '.img.xen'))
        else:
            ship(new_id, os.path.join(WOR_PNG, src + '.png'))
    for new_id, src in EXTRA_TEXTURES.items():
        ship(new_id, os.path.join(WOR_PNG, src + '.png'))
    for new_id, src in wor_1g.TEXTURES.items():
        if os.path.isabs(src):          # full path to an extracted png (other WoR paks)
            ship(new_id, src)
            continue
        p = os.path.join(WOR_PNG, src + '.png')
        ship(new_id, p if os.path.exists(p) else os.path.join(WOR_UI_PNG, src + '.png'))
    # multiplier: GH3:WoR's images, one copy cropped out of each 2048x256 strip
    for new_id, src in wor_1g.MULT_NORMAL + wor_1g.MULT_SP:
        ship(new_id, os.path.join(paths.GH3WOR_PNG, src + '.png'), (1, 1, 155, 138), wor_1g.BADGE_TEX)
    # 2.04: each badge keeps its ring + arm; the stick (the same in all eight) is its own texture (wor_1g.split_badge)
    stick = os.path.join(work, wor_1g.MULT_STICK + '.png')
    for k, (new_id, src) in enumerate(wor_1g.MULT_NORMAL + wor_1g.MULT_SP):
        wor_1g.split_badge(os.path.join(work, new_id + '.png'), stick if k == 0 else None)
        sources[new_id]['split'] = 'ring'
    pngs.append(stick)
    sources[wor_1g.MULT_STICK] = {'src': os.path.join(paths.GH3WOR_PNG, wor_1g.MULT_NORMAL[0][1] + '.png'),
                                  'box': (1, 1, 155, 138), 'flip': False, 'split': 'stick'}
    # WoR's numeral font, converted from the Xbox format (same layout, PC texture), shipped in the theme pak
    for font_id, src in list(wor_1g.FONT_SRC.items()) + list(wor_vocals.FONT_SRC.items()):   # + WoR's lyric font
        wor_font.convert(src, os.path.join(pak_src, font_id + '.fnt.xen'))
        sources[font_id] = {'src': src, 'box': None}
    # note-streak counter: GH3:WoR's light images (state 0 off, 1 half, 2 lit). Never under the DE's own names
    # (HUD_score_light_*): stock themes use those too, and unloading our pak on a theme switch took them away
    # ("MISSING TEXTURE" on WT/WT+). Only unique names, which the HUD fixes plugin sets; plus WoR's x1 pink set.
    for name, src in wor_1g.OWN_LIGHTS.items():
        ship(name, os.path.join(paths.GH3WOR_PNG, src + '.png'))
    for name, src in wor_1g.PINK_LIGHTS.items():
        p = os.path.join(paths.GH3WOR_PNG, src + '.png')
        if name.startswith('WoR_HUD_light_0'):
            ship(name, p)
        else:
            out = os.path.join(work, name + '.png')
            wor_art.tint_luma(p, out, wor_1g.PINK_TINT)
            pngs.append(out)
            sources[name] = {'src': p, 'box': None, 'flip': False, 'tint_luma': list(wor_1g.PINK_TINT)}
    # star-power fill: WoR's SP_Fill01 under our own segment names only (the DE's hud_rock_tube_glow_full(_b) are
    # shared with stock themes, see the streak lights above), cut into the slanted
    # parallelogram the segments expect; the colour comes from the segments' rgba, as in WoR. Flipped: the star power
    # tube is mirrored but the DE overwrites the segments' scale, so the mirror is baked into the texture.
    seg_h, seg_w = wor_1g.seg_canvas_size()
    for name in [ours for _, ours in wor_1g.SP_FILL_NAMES]:
        ship(name, os.path.join(WOR_PNG, 'SP_Fill01.png'), wor_1g.SP_FILL_BAND, (64, 16), flip=wor_1g.SP_FILL_FLIP)
        wor_art.slant_band(os.path.join(work, name + '.png'), wor_1g.sp_slant_geom(), wor_1g.SP_FILL_COLS, seg_h, seg_w)
        wor_art.tint_rgb(os.path.join(work, name + '.png'), wor_1g.SP_FILL_RGBA)     # colour baked in (sprites are white)
    # full-length fill for the plugin's smooth meter: the charging look (GH5's darker teal)
    full = os.path.join(work, wor_1g.SP_FULL_NAMES[0] + '.png')
    wor_art.tube_fill(os.path.join(WOR_PNG, 'SP_Base.png'), os.path.join(WOR_PNG, 'SP_Fill01.png'),
                      (wor_1g.SP_FILL_BAND[1], wor_1g.SP_FILL_BAND[3]), (35, 63), wor_1g.SP_FILL_ROWS,
                      int(wor_1g.SP_RIM), wor_1g.SP_CHARGING_RGBA, full, center=wor_1g.TEX_CENTER,
                      flat_bottom=wor_1g.SP_FLAT_BOTTOM)
    pngs.append(full)
    sources[wor_1g.SP_FULL_NAMES[0]] = {'src': os.path.join(WOR_PNG, 'SP_Fill01.png'),
                                        'shape': os.path.join(WOR_PNG, 'SP_Base.png'), 'box': None, 'flip': False}
    # ready look: WoR's Mat_Sp_Ready_Fire (SP_Fill_Glow02 under WoR's noise) as a seamless 60 fps loop; the _b fill
    # (what the DE picks when charged) is its first frame
    glow02 = paths.wor('basic_gems_png', 'a1c363bd.png')
    noise = paths.wor('ui_shared_png2', 'noise_32x32x32.png')
    # + WoR's tube lightning (Tesla needle: Lightining_arc_anim01, 16 frames at 20 fps) along the fill's centre
    arc_src = paths.wor('basic_gems_png', '0c30522c.png')
    frames = wor_art.plasma_frames(full, glow02, noise, wor_1g.SP_PLASMA_FRAMES, **wor_1g.SP_PLASMA_COLOURS,
                                   core_k=wor_1g.SP_PLASMA_CORE_K,
                                   arc=dict(png=arc_src, rows=wor_1g.SP_FILL_ROWS, center=wor_1g.TEX_CENTER,
                                            every=round(wor_1g.SP_PLASMA_FPS / 20), **wor_1g.SP_ARC))
    # the fill and the plasma kept inside the glass down to its end's arch (user 2026-10-27: a corner leaked out at the
    # bottom left, then the fill ended flat above the arch)
    # 2026-10-27 (user: the top and bottom arcs "angled EXACTLY like the middle needle"): the bottom ring is the half
    # divider's needle art again, at its rotation and scale (bake_screen_needle, SP_NEON_X_K 1, no extra turn), placed
    # on the fill's last row (now the glass end), then kept inside the tube's own outline so its ends can't stick out
    base_png = os.path.join(WOR_PNG, 'SP_Base.png')
    glass = wor_1g.glass_mask(base_png)
    tube_a = Image.open(base_png).convert('RGBA').getchannel('A')
    needle = os.path.join(WOR_PNG, wor_1g.SP_NEON_NEEDLE + '.png')
    nc, nh = os.path.join(work, '_neon_core.png'), os.path.join(work, '_neon_halo.png')
    # the bottom arc (user 2026-10-28: "the same as the needle in the rock meter except it is glowing blue"): WoR's own
    # SB_Tubeglow01 (the needle's glowing version, the rock meter's needle glow: crisp arc + its soft halo on black, the
    # needle's frame) tinted SP_NEON_BOTTOM_TINT, its brightness as alpha; nh holds it, nc stays empty
    # (2026-10-28: SB_Tubeglow01's longer, rounder arc crossed the fill diagonally once baked; the needle's own line,
    # glowing cyan with a light blur, as the user describes it)
    wor_art.neon_sprite(needle, nc, nh, wor_1g.SP_NEON_BOTTOM_RGB, *wor_1g.SP_NEON_BOTTOM_HALO, *wor_1g.SP_NEON_BOTTOM_CORE_BLUR)
    wor_art.recolour(nc, wor_1g.SP_NEON_BOTTOM_CORE)
    neon = Image.open(nh).convert('RGBA')
    neon.alpha_composite(Image.open(nc).convert('RGBA'))

    def finish(fill):
        # 2026-10-28: no baked bottom arc any more (with WoR's SB_Tubeglow01 it crossed the fill diagonally ~8 px over
        # the cap); the sp_glow_bottom sprite alone is the bottom arc
        if not wor_1g.SP_BAKE_BOTTOM_ARC:
            return wor_1g.clip_to(wor_1g.clip_to(fill, glass), tube_a)
        if wor_1g.SP_BOTTOM_TRACE:   # 2026-10-28: the arc traced on the fill's own bottom contour (the glass end's arch)
            return wor_1g.clip_to(wor_art.neon_edge(wor_1g.clip_to(fill, glass), wor_1g.SP_NEON_BOTTOM_RGB,
                                                    core_rgb=wor_1g.SP_NEON_BOTTOM_CORE, end_row=wor_1g.glass_end_row,
                                                    **wor_1g.SP_BOTTOM_TRACE), tube_a)
        return wor_1g.clip_to(wor_1g.bake_screen_needle(wor_1g.clip_to(fill, glass), neon, rot_deg=wor_1g.SP_MARKER_ROT
                                                        + wor_1g.SP_NEON_BOTTOM_ROT, shift=wor_1g.SP_BOTTOM_ARC_SHIFT), tube_a)
    finish(Image.open(full).convert('RGBA')).save(full)
    frames = [finish(f) for f in frames]

    # the plasma frames ride in the always-loaded UI pak (no 4 MiB cap there): the plugin swaps them in by name, so
    # they need not be in the theme pak; the _b fill (picked by the DE itself) stays in the theme pak
    for name, im in zip(wor_1g.SP_PLASMA_NAMES + [wor_1g.SP_FULL_NAMES[1]], frames + [frames[0]]):
        out = os.path.join(work, name + '.png')
        im.save(out)
        (ui_pngs if name in wor_1g.SP_PLASMA_NAMES else pngs).append(out)
        sources[name] = {'src': glow02, 'noise': noise, 'shape': full, 'arc': arc_src, 'box': None, 'flip': False}
    # ready burst: WoR's Ball_lightning01 (4x4 cells of 32 px)
    ball = paths.wor('basic_gems_png', '249c3fc1.png')
    for i, name in enumerate(wor_1g.SP_BALL_NAMES):
        ship(name, ball, (32 * (i % 4), 32 * (i // 4), 32 * (i % 4) + 32, 32 * (i // 4) + 32), (32, 32))
    # battle: quickplay's star power strike (the bolt sheet's 8 cells) in red on a new power-up's gem
    # (tools/wor_battle.py BOLT_*); the UI pak, like the plasma frames
    bolt_cells = [os.path.join(work, name + '.png') for name in wor_battle.BOLT_NAMES]
    wor_art.bolt_sheet(arc_src, None, cells=len(bolt_cells), core=wor_battle.BOLT_CORE, glow=wor_battle.BOLT_RGB,
                       cell_pngs=bolt_cells)
    for name, out in zip(wor_battle.BOLT_NAMES, bolt_cells):
        ui_pngs.append(out)
        sources[name] = {'src': arc_src, 'bolt_cell': name, 'core': list(wor_battle.BOLT_CORE), 'glow': list(wor_battle.BOLT_RGB)}
    # WoR's star-earned burst (tools/wor_star_burst.py): frames lifted from WoR footage, cached in WOR_EXTRACT; the UI pak
    for name, src in zip(wor_star_burst.NAMES, wor_star_burst.frames()):
        ui_pngs.append(src)
        sources[name] = {'src': paths.WOR_VIDEO, 'star_burst': name}
    # WoR's straight star-progress bar and song progress line: soft-edged strips from hud_progression_bar_lead's
    # vertical profile (the DE tints the star bar), the same dot at both tips, WoR's dark progress track
    lead = os.path.join(WOR_PNG, 'hud_progression_bar_lead.png')
    for name, core in ((wor_1g.STAR_BAR_NAME, 0.0), (wor_1g.PROG_FILL_NAME, 0.0), (wor_1g.PROG_TICK_NAME, 0.0)):
        out = os.path.join(work, name + '.png')
        wor_art.soft_strip(lead, out, core=core)
        pngs.append(out)
        sources[name] = {'src': lead, 'box': None, 'flip': False, 'strip': core}
    for name, rgb in ((wor_1g.STAR_LEAD_NAME, wor_1g.STAR_LEAD_RGB), (wor_1g.PROG_LEAD_NAME, wor_1g.PROG_LEAD_RGB)):
        out = os.path.join(work, name + '.png')
        wor_art.comet(lead, out, rgb, head=wor_1g.COMET_HEAD, tail_a=0.0)      # the extracted dot as a soft white aura ball, no tail
        pngs.append(out)
        sources[name] = {'src': lead, 'box': None, 'flip': False, 'comet': list(rgb)}
    ship(wor_1g.PROG_BACK_NAME, os.path.join(WOR_PNG, 'hud_song_progression_back.png'))
    # the star's fire glow (WoR FC_GLOW: band_HUD_gold_star_glow under Fire_2D noise) as a loop the plugin plays.
    # No desc has named it since 2026-10-07 (wor_1g: the 'star_fire' sprite was removed), so the plugin never finds
    # it; the frames ride in the UI pak (2026-12-02: 102 KB the theme pak needed for the band star's socket copies)
    star_glow = os.path.join(WOR_PNG, 'band_HUD_gold_star_glow.png')
    for name, im in zip(wor_1g.STAR_FIRE_NAMES, wor_art.fire_frames(star_glow, noise, wor_1g.STAR_FIRE_FRAMES)):
        out = os.path.join(work, name + '.png')
        im.save(out)
        ui_pngs.append(out)
        sources[name] = {'src': star_glow, 'noise': noise, 'box': None, 'flip': False}
    # bottom glow and fill-top cap: WoR's SB_Tubeglow01 under unique names
    # neon needles (SB_TubeNeedle01's own frame, drawn like the half divider): the fill-top cap as white core + blue
    # halo (two sprites), the bottom one as both in one texture (one sprite, shown charging and ready)
    caps = [os.path.join(work, n + '.png') for n in wor_1g.SP_GLOW_NAMES[1:]]
    # the charged top glow (2026-10-28: the needle-shaped cap hooked left of the fill; WoR's is a compact level band
    # across the fill top): soft ellipses, core and halo, drawn level and turned to WoR's slope by the sprites (SP_CAP_ROT)
    wor_art.glow_ellipse(caps[0], wor_1g.SP_CAP_CORE_SIZE, wor_1g.SP_NEON_TOP_CORE, wor_1g.SP_NEON_CORE_BLUR[0])
    wor_art.glow_ellipse(caps[1], wor_1g.SP_CAP_HALO_SIZE, wor_1g.SP_NEON_RGB, wor_1g.SP_NEON_HALO[0],
                          gain=wor_1g.SP_CAP_HALO_GAIN)
    # the bottom glow has its own colour and spread (user 2026-10-28: "fix the color and blur spread of the cyan arc
    # in the bottom"; WoR's is a broad saturated cyan band): the sprite reuses the baked bottom neon built above
    bottom = Image.open(nh).convert('RGBA')
    bottom.alpha_composite(Image.open(nc).convert('RGBA'))
    if wor_1g.SP_TOP_EDGE:   # 2026-10-28: the sprite is the charging fill's soft top edge instead
        bottom = None
    caps.insert(0, os.path.join(work, wor_1g.SP_GLOW_NAMES[0] + '.png'))
    if bottom is None:
        wor_1g.edge_texture(caps[0])
    else:
        bottom.save(caps[0])
    for n, c in zip(wor_1g.SP_GLOW_NAMES, caps):
        pngs.append(c)
        sources[n] = {'src': os.path.join(WOR_PNG, wor_1g.SP_NEON_NEEDLE + '.png'), 'neon': list(wor_1g.SP_NEON_RGB), 'box': None, 'flip': False}
    battle_tex = wor_battle.textures(work)
    for name, im in list(battle_tex.items()) + list(wor_mp.textures(battle_tex).items()):   # battle + multiplayer tubes
        out = os.path.join(work, name + '.png')
        im.save(out)
        pngs.append(out)
    sources.update(wor_battle.sources())
    sources.update(wor_mp.sources())
    for name, im in wor_versus.textures(work).items():     # versus meter, placing badges, multiplayer SP tube
        out = os.path.join(work, name + '.png')
        im.save(out)
        pngs.append(out)
    sources.update(wor_versus.sources())
    for name, im in wor_band.textures().items():      # WoR's band multiplier bulb, one per value
        out = os.path.join(work, name + '.png')
        im.save(out)
        pngs.append(out)
    sources.update(wor_band.sources())
    for name, im in wor_vocals.textures().items():    # vocalist meter panel, multiplier images
        out = os.path.join(work, name + '.png')
        im.save(out)
        (ui_pngs if name in wor_vocals.UI_TEX else pngs).append(out)     # grade words + phrase fill: the UI pak
    sources.update(wor_vocals.sources())
    # (the multiplayer tubes are copies of the 1-player tube since 2026-10-22: no WoR_HUD_vsseg / vs_sptube any more)
    p = os.path.join(work, NONE + '.png')          # transparent placeholder (hides sprites)
    open(p, 'wb').write(blank_png(4, 4))
    pngs.append(p)
    json.dump(sources, open(os.path.join(ROOT, 'build', 'texture_sources.json'), 'w'), indent=1)
    preview = os.path.join(ROOT, 'build', 'preview')
    shutil.rmtree(preview, ignore_errors=True)
    os.makedirs(preview)
    for p in pngs + ui_pngs:
        shutil.copy(p, preview)
    # the star power tube's textures at a higher resolution than their art (wor_1g.SP_TEX_SS / SP_PLASMA_SS); the
    # previews keep the art size (mock tools, battle tube baking)
    for p in pngs + ui_pngs:
        n = os.path.splitext(os.path.basename(p))[0]
        k = wor_1g.SP_TEX_SS if n in wor_1g.SP_SS_NAMES else wor_1g.SP_PLASMA_SS if n in wor_1g.SP_PLASMA_NAMES else 1
        if k > 1:
            supersample(p, k)
    if pngs:
        # all DXT5: raw PNG inside the theme pak made the DE fall back to the stock HUD pak (no textures at all)
        run(['node', os.path.join(TOOLS, 'png2img.js'), pak_src, *pngs], TOOLS)
    sdk('createpak', pak_src, '-out', os.path.join(OUT, f'{PAK_NAME}.pak.xen'), cwd=os.path.dirname(SDK))
    assert os.path.exists(os.path.join(OUT, f'{PAK_NAME}.pak.xen')), 'createpak failed'
    build_border_gempak(work)
    build_ui_pak(ui_pngs)
    dark_load, dark_secs = dark_metal_sections(work)

    # Register the pak with the HUD pak-links table through the DE's own AddToGlobalStruct helper (0x325bc724),
    # exactly how the DE registers highway-mod paks (script 0x7c73dda7).
    load = ('Script WoR_HUD_Load [\n'
            '\t:i $printf$%s("WoR_HUD: registering Warriors of Rock HUD theme")\n'
            '\t:i $change$$[8ef7f1be]$ = (~$WoR_HUD_themes$)\n'
            '\t:i $change$$[1f644846]$ = (~$WoR_HUD_choices$)\n'
            # The DE reads HUDTheme from the ini before mods load and matches it against the menu choices; "ghwor"
            # wasn't there yet, so booting with WoR as the saved theme fell back to the first choice's paks (MISSING
            # TEXTURE). Re-read it now, the way the DE re-reads Gem Theme after mods (script 0x1727e98d).
            '\t:i $[67da6f76]$(~$[f26e4c1f]$->$[c98b95d8]$)\n'
            '\t:i $printf$%s("WoR_HUD: HUD Theme re-read from the ini after registering ghwor")\n'
            f'\t:i $WoR_HUD_link$ = :s{{$name$ = %s("{PAK_NAME}"):s}}\n'
            f'\t:i $[325bc724]$$id$ = $[cbcd0af1]$$field$ = ${PAK_NAME}$$element$ = %GLOBAL%$WoR_HUD_link$\n'
            '\t:i $printf$%s("WoR_HUD: theme pak registered with the HUD pak links")\n'
            + ''.join(f'\t:i $WoR_HUD_gemlink$ = :s{{$name$ = %s("{dst}"):s}}\n'
                      f'\t:i $[325bc724]$$id$ = $[af130dc4]$$field$ = $[{key}]$$element$ = %GLOBAL%$WoR_HUD_gemlink$\n'
                      for key, _, dst, _ in wor_1g.BORDER_GEM_PAKS) +
            '\t:i $printf$%s("WoR_HUD: every stock gem theme repointed to its copy with the WoR highway border")\n' +
            dark_load + SP_HIGHWAY_LOAD + wor_ui.load_script() + wor_menus.load_script() + wor_yourock.load_script() +
            '\t:i endfunction\n]\n')

    # Scripts first: the compiler was seen to silently drop a Script placed after the large desc sections.
    src = '\n\n'.join(['Unknown [GHWT_HEADER]', load, CAREER_METER_SCRIPT, SIXTH_STAR_SCRIPT, STAR_SPARKS_SCRIPT, wor_star_burst.script(), PRACTICE_GUARD_SCRIPT, TEST_AUTOLAUNCH_SCRIPT, SP_HIGHWAY_SCRIPTS, sp_fx, wor_ui.SCRIPTS, wor_menus.SCRIPTS, wor_yourock.scripts(), wor_battle.scripts(), wor_modes.SCRIPTS, wor_versus.SCRIPTS, wor_mp.SCRIPTS, wor_band.SCRIPTS, wor_vocals.SCRIPTS, wor_vocals.grade_scripts(), wor_vocals.paint_scripts(), wor_karaoke.scripts(), themes2, choices2, *layouts,
                       *descs, *dark_secs, sp_highway_colours(), wor_ui.pill_theme_struct(), wor_ui.loading_desc(), wor_battle.layout_struct(),
                       *wor_menus.sections(ui_wtde), wor_vocals.global_sections(vocals_fx), wor_vocals.phrase_qualities(vocals_qb), 'SectionInteger WoR_HUD_sp_sfx_set 0']) + '\n'
    open(os.path.join(OUT, f'{MOD_NAME}.txt'), 'w', encoding='utf-8').write(src)
    open(os.path.join(OUT, 'Mod.ini'), 'w').write(mod_ini('GH5 / Warriors of Rock HUD', MOD_DESCRIPTION, VERSION))
    sdk('compile', f'{MOD_NAME}.txt', cwd=OUT)
    assert os.path.exists(os.path.join(OUT, f'{MOD_NAME}.qb.xen')), 'compile failed'
    # Guard: decompile the binary and check every section made it (script bytecode is encoded, so the strings are
    # not visible in the raw file).
    rt = os.path.join(work, 'roundtrip')
    os.makedirs(rt)
    shutil.copy(os.path.join(OUT, f'{MOD_NAME}.qb.xen'), rt)
    sdk('decompile', f'{MOD_NAME}.qb.xen', cwd=rt)
    back = open(os.path.join(rt, f'{MOD_NAME}.txt'), encoding='utf-8', errors='replace').read()
    want = len(re.findall(r'^(?:Section\w+|Script) ', src, re.M))
    got = len(re.findall(r'(?:Section\w+|Script) \S+\s*(?:babeface\s*)?[\[{]|Section(?:Integer|Float) \S+ -?[\d.]+', back))   # numbers: no brace
    lost = [t for t in re.findall(r'\$printf\$%s\("([^"]+)"\)', src) if t not in back]
    if got != want or lost:
        raise RuntimeError(f'round trip lost sections: {got}/{want} decompiled; missing printf: {lost}')
    # 2.16 (polish 4.19): our copy of the DE's 0x68e7427a must decompile to the DE's body but for the 4 materials
    m = re.search(rf'^Script (?:WoR_HUD_sp_highway_fx|0x{qbkey("WoR_HUD_sp_highway_fx")})\b[^\n]*\[\n(.*?\n)\]\n', back,
                  re.S | re.M | re.I)
    if not m:
        raise RuntimeError('WoR_HUD_sp_highway_fx not found in the round trip')
    ours = m.group(1)
    for key in (SP_SIDE_MAT, f'[{qbkey(SP_SIDE_MAT)}]', f'0x{qbkey(SP_SIDE_MAT)}'):
        ours = ours.replace(f'${key}$', '$Mat_sidebar_GLOW_02$')

    def f4(s):          # the decompiler prints 6 decimals: a float can come back 1 ulp off (12.199998 -> 12.199997)
        return re.sub(r'%f\((-?[\d.]+)\)', lambda q: f'%f({float(q.group(1)):.4f})', s)
    if f4(ours) != f4(sp_fx_de):
        import difflib
        diff = list(difflib.unified_diff(sp_fx_de.splitlines(), ours.splitlines(), lineterm='', n=1))[:20]
        raise RuntimeError('WoR_HUD_sp_highway_fx round trip differs from the DE\'s 0x68e7427a:\n' + '\n'.join(diff))
    print('built', OUT, '| descs:', len(descs), '| textures:', len(TEXTURES), '| pak:', os.path.getsize(os.path.join(OUT, f'{PAK_NAME}.pak.xen')), 'bytes')

    if '--install' in sys.argv:
        dst = os.path.join(GAME, 'DATA', 'MODS', MOD_NAME)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(OUT, dst, ignore=shutil.ignore_patterns('*.txt', '*.pak.xen'))
        # the theme pak and the border gem pak go where the stock paks live
        shutil.copy(os.path.join(OUT, f'{PAK_NAME}.pak.xen'), os.path.join(GAME, 'DATA', 'PAK', f'{PAK_NAME}.pak.xen'))
        for _, _, gem_pak, _ in wor_1g.BORDER_GEM_PAKS:
            shutil.copy(os.path.join(OUT, gem_pak + '.pak.xen'), os.path.join(GAME, 'DATA', 'PAK'))
            print('installed DATA\\PAK\\' + gem_pak + '.pak.xen')
        shutil.copy(os.path.join(OUT, f'{wor_ui.UI_PAK}.pak.xen'), os.path.join(GAME, 'DATA', 'PAK'))
        print('installed DATA\\PAK\\' + wor_ui.UI_PAK + '.pak.xen')
        print('installed to', dst, '+ DATA\\PAK\\' + PAK_NAME + '.pak.xen')
        # (menu music is no longer installed from here: the All Menu Songs Installer builds the collection, levelled)

    if '--package' in sys.argv:
        package()


# Star power highway effect (WoR's Create_Highway_Star_Power_Effect): the DE ports it as 0x68e7427a (cyan glow strips
# along both rails, star outlines drifting up them, a glow rush at the strikeline; faded out by 0xb2114e69) but never
# runs it, never sets its switch af5331bb (ghwt / gh6_standard 0x8f24bf5c / gh6_pandora) and lacks its colour table
# 0x4eb4832b and materials. The mod supplies those; plugin 1.23 wraps GH_Star_Power_Verb_On / _Off (run at star power
# on / off with the player) by moving each DE script's symbol data to the *_orig placeholder below and putting the
# wrapper in its place, so the DE's own sound logic still runs untouched. The wrapper also creates the rush's parent
# fretbar_containerp<n>, which only WoR's highway had (its absence crashed 1.23; plugin 1.24 guards missing parents).
SP_HIGHWAY_MATERIALS = ('Mat_sidebar_GLOW_02', 'Mat_Star03')
SP_HIGHWAY_TEXTURES = ((0xd96d3be3, os.path.join(paths.WOR_EXTRACT, 'basic_gems_png', 'd96d3be3.png')),   # sidebar01_glow02
                       (0x42235207, os.path.join(paths.WOR_EXTRACT, 'basic_gems_png', '42235207.png')))   # Star03
# 2.16 (polish 4.19, mock_polish_v1 sheet 4, approved): our star power halo spilled 40-50 units outside the guitar
# rails (WoR's stays within ~6). The rails' glow sprites (the DE's 0x68e7427a: sidebar_Left / Right (2) _SPGlowp<n>)
# get their own material: WoR's Mat_sidebar_GLOW_02 on a copy of its texture whose outer half (texel columns 16..31 as
# drawn, 2.16b: see sp_side_glow_png; the right rail's sprite is mirrored) fades out from SP_SIDE_CUT keep to end canvas
# units outside the rail line. The
# strikeline rush (sidebar_Center_SPRush) keeps WoR's material: it is centred, the whole texture shows. Our copy of
# 0x68e7427a (sp_highway_fx_script) differs from the DE's only in those 4 materials. Calibration (run 023418, t175 vs
# t160: the halo's G - R off four rails fit to the texture's profile, rms ~1): a texel is 4.4 (rows 410..450) to 5.3
# (650..690) canvas units, its centre line 7 to 2 units inside the rail line; the cut uses rows ~550's (4.85, 4.8),
# so it ends ~4.5 units out near the top of that span and ~11.5 near the bottom.
SP_SIDE_MAT = 'WoR_HUD_sp_side_glow'
SP_SIDE_TEX_PATH = 'tex\\models\\highway\\wor_hud_sp_side_glow.dds'
SP_SIDE_CUT = {'keep': 3.0, 'end': 8.0, 'texel': 4.85, 'inside': 4.8}
SP_SIDE_SPRITES = ('namel', 'namel2', 'namer', 'namer2')     # the DE script's id variables of the rail glows
# 2.16c (4.19 for real): run band-20261202-121532 (2.16b) showed the outer halo unchanged by EITHER cut: outside the
# rails its G matches run 023418's (pre-2.16, uncut) within 1-3 from 6 to 45 px out, on every rail, static over 20 s.
# It is World Tour's own star power side glow, which setup_highway (hw/guitar_highway) creates for every theme in
# starpower_container_left / right<n>: sidebar_left_glow<n> / sidebar_Right_glow<n>, material sys_Starpower_SDGLOW
# (additive, colour col_Sideglow_blue = the gem FX theme's glow_color, cyan by default), placed 55 * starpower_fx_scale
# OUTSIDE the rail along it; the engine shows the containers at star power on, GuitarEvent_StarPowerOff fades them.
# WoR has no such sprite. WoR_HUD_sp_verb_on hides both at each star power on. The same halo clipped at the 16:9 border
# (px 320 / 2240, rows 990+) was the "hard edge" seen in star power. So the SP_SIDE_CUT calibration (texel 4.85) fitted
# THIS glow, not WoR's sprite, whose glow stays within ~15 px of the rail line (2.16b vs 2.16 vs 023418, inside).
SP_DE_SIDE_GLOWS = ('sidebar_left_glow', 'sidebar_Right_glow')


def sp_side_key():
    import zlib
    return ~zlib.crc32(SP_SIDE_TEX_PATH.lower().encode()) & 0xffffffff


def sp_side_glow_png(out_dir):
    """2.16 (4.19): WoR's rail glow texture (32 x 128, its centre line between columns 15 and 16; alpha symmetric about
    it) with its outer half faded out by SP_SIDE_CUT (smoothstep over keep..end canvas units outside the rail line).
    2.16b: the outer half is columns 16..31. 2.16 cut columns 0..15 (the left sprite has scale +1.5, so they looked
    like its left / outer side), and run band-20261202-115533 showed that half is drawn INSIDE the rails: in star power
    the left rails' inner glow fell to the no-star-power level (G 32-41 vs 2.15a's 77-93, 1..12 units in) while the
    outer halo stayed at 2.15a's (G 120-131 1..10 units out). The highway's sidebar containers turn the sprites over."""
    import numpy as np
    a = np.asarray(Image.open(SP_HIGHWAY_TEXTURES[0][1]).convert('RGBA')).astype(float)
    c = SP_SIDE_CUT
    j = np.arange(a.shape[1])
    d = ((j + 0.5) - a.shape[1] / 2) * c['texel'] - c['inside']             # canvas units outside the rail line
    t = np.clip((d - c['keep']) / (c['end'] - c['keep']), 0, 1)
    keep = np.where(j >= a.shape[1] // 2, 1 - t * t * (3 - 2 * t), 1.0)
    a[..., 3] *= keep[None, :]
    os.makedirs(out_dir, exist_ok=True)
    p = os.path.join(out_dir, 'wor_hud_sp_side_glow.png')
    Image.fromarray(a.round().clip(0, 255).astype(np.uint8), 'RGBA').save(p)
    return p


def sp_side_material_group():
    """2.16 (4.19): WoR's Mat_sidebar_GLOW_02 group renamed SP_SIDE_MAT, on SP_SIDE_TEX_PATH"""
    g = wor_material_group('Mat_sidebar_GLOW_02')
    n = g.count('StructQBKey name = Mat_sidebar_GLOW_02\n') + g.count('textureproperty = tex\\models\\highway\\sidebar01_glow02.dds\n')
    assert n == 2, n
    return (g.replace('StructQBKey name = Mat_sidebar_GLOW_02\n', f'StructQBKey name = {SP_SIDE_MAT}\n')
             .replace('textureproperty = tex\\models\\highway\\sidebar01_glow02.dds\n', f'textureproperty = {SP_SIDE_TEX_PATH}\n'))


def sp_highway_fx_script(starpower_text):
    """2.16 (4.19): the DE's 0x68e7427a (WoR's highway star power effect, guitar_starpower.qb) as WoR_HUD_sp_highway_fx,
    the rails' 4 glow sprites (SP_SIDE_SPRITES) on SP_SIDE_MAT; returns (script, the DE's body for the round trip)"""
    m = re.search(r'^Script 0x68e7427a\b[^\n]*\[\n(.*?\n)\]\n', starpower_text, re.S | re.M)
    body = m.group(1)
    parts = body.split(':i $CreateScreenElement$:s{')
    hit = 0
    for i, p in enumerate(parts[1:], 1):
        head = p[:p.index(':i :s}')]
        if any(re.search(rf'\$id\$ = %GLOBAL%\${v}\$\n', head) for v in SP_SIDE_SPRITES):
            assert head.count('$material$ = $Mat_sidebar_GLOW_02$') == 1, head
            parts[i] = p.replace('$material$ = $Mat_sidebar_GLOW_02$', f'$material$ = ${SP_SIDE_MAT}$', 1)
            hit += 1
    assert hit == len(SP_SIDE_SPRITES), hit
    new = ':i $CreateScreenElement$:s{'.join(parts)
    assert new.count('$Mat_sidebar_GLOW_02$') == 1           # the strikeline rush's
    return 'Script WoR_HUD_sp_highway_fx [\n' + new + ']\n', body
SP_HIGHWAY_LOAD = ('\t:i if $[4c1beb8d]$$value$ = $WoR_HUD_sp_highway$\n'
                   '\t\t:i $change$$[af5331bb]$ = $[8f24bf5c]$\n'
                   '\t\t:i $printf$%s("WoR_HUD: WoR highway star power effect on")\n'
                   '\t:i endif\n')
SP_HIGHWAY_SCRIPTS = (
    'Script WoR_HUD_sp_verb_on [\n'
    '\t:i if $[4c1beb8d]$$value$ = $WoR_HUD_sp_highway$\n'
    '\t\t:i $change$$[af5331bb]$ = $[8f24bf5c]$\n'
    # the strikeline rush's parent: WoR's setup_highway made fretbar_containerp<n> (centred in the gem container); the
    # DE doesn't, and a missing parent crashes the game. The DE's gem container has the highway centred at x 640.
    '\t\t:i $FormatText$$checksumname$ = $fretbar_id$%s("fretbar_containerp%p")$p$ = %GLOBAL%$player$$addtostringlookup$ = $true$\n'
    '\t\t:i $FormatText$$checksumname$ = $gem_id$%s("gem_containerp%p")$p$ = %GLOBAL%$player$$addtostringlookup$ = $true$\n'
    '\t\t:i if NOT $ScreenElementExists$$id$ = %GLOBAL%$fretbar_id$\n'
    '\t\t\t:i if $ScreenElementExists$$id$ = %GLOBAL%$gem_id$\n'
    '\t\t\t\t:i $CreateScreenElement$:s{\n'
    '\t\t\t\t\t:i $type$ = $ContainerElement$\n'
    '\t\t\t\t\t:i $id$ = %GLOBAL%$fretbar_id$\n'
    '\t\t\t\t\t:i $parent$ = %GLOBAL%$gem_id$\n'
    '\t\t\t\t\t:i $Pos$ = %vec2(640.0,0.0)\n'
    '\t\t\t\t\t:i $just$ = :a{$center$$center$:a}\n'
    '\t\t\t\t:i :s}\n'
    '\t\t\t:i endif\n'
    '\t\t:i endif\n'
    # 2.16 (polish 4.19): our copy of the DE's 0x68e7427a, the rails' glow cut outside them (sp_highway_fx_script)
    '\t\t:i $spawnscriptnow$$WoR_HUD_sp_highway_fx$$params$ = :s{$player$ = %GLOBAL%$player$:s}\n'
    # 2.16c (polish 4.19): hide World Tour's own star power side glows (SP_DE_SIDE_GLOWS): the 40-50 unit halo outside
    # the rails was theirs, not WoR's sprites'
    + ''.join(
        f'\t\t:i $FormatText$$checksumname$ = $WoR_HUD_side_glow$%s("{n}p%p")$p$ = %GLOBAL%$player$$addtostringlookup$ = $true$\n'
        '\t\t:i if $ScreenElementExists$$id$ = %GLOBAL%$WoR_HUD_side_glow$\n'
        '\t\t\t:i %GLOBAL%$WoR_HUD_side_glow$.$se_setprops$$hide$\n'
        '\t\t:i endif\n' for n in SP_DE_SIDE_GLOWS) +
    # a vocalist: our flag for the plugin (1.58: cyan now line and glow bands on the vocal highway)
    '\t\t:i if $playerinfoequals$%GLOBAL%$player$$part$ = $Vocals$\n'
    '\t\t\t:i $change$$WoR_HUD_vocal_sp$ = %i(1)\n'
    '\t\t:i endif\n'
    # Star Power Activation SFX "HUD Theme Dependent" (default) falls back to World Tour's sounds; with this theme it
    # plays Band Hero's (user, 2026-10-10) until star power ends. A sound the player picked stays as it is.
    '\t\t:i if (~$[0f3ca55b]$ = $default$)\n'
    '\t\t\t:i $change$$[0f3ca55b]$ = $[aa840d4f]$\n'
    '\t\t\t:i $change$$WoR_HUD_sp_sfx_set$ = %i(1)\n'
    '\t\t:i endif\n'
    '\t:i else \n'
    '\t\t:i $change$$[af5331bb]$ = $[09982fd5]$\n'
    '\t:i endif\n'
    '\t:i $WoR_HUD_sp_verb_on_orig$$player$ = %GLOBAL%$player$\n'
    '\t:i endfunction\n]\n\n'
    'Script WoR_HUD_sp_verb_off [\n'
    '\t:i if $[4c1beb8d]$$value$ = $WoR_HUD_sp_highway$\n'
    '\t\t:i $spawnscriptnow$$[b2114e69]$$params$ = :s{$player$ = %GLOBAL%$player$:s}\n'
    '\t:i endif\n'
    '\t:i if $playerinfoequals$%GLOBAL%$player$$part$ = $Vocals$\n'
    '\t\t:i $change$$WoR_HUD_vocal_sp$ = %i(0)\n'
    '\t:i endif\n'
    '\t:i $WoR_HUD_sp_verb_off_orig$$player$ = %GLOBAL%$player$\n'
    '\t:i if (~$WoR_HUD_sp_sfx_set$ = %i(1))\n'
    '\t\t:i $change$$[0f3ca55b]$ = $default$\n'
    '\t\t:i $change$$WoR_HUD_sp_sfx_set$ = %i(0)\n'
    '\t:i endif\n'
    '\t:i endfunction\n]\n\n'
    # Star Power Awarded SFX: WoR's sound IS Band Hero's (WoR global_sfx sp_awarded1/2 vs the DE's: envelope
    # correlation 0.96 / 0.85, 2026-10-10). With this theme the DE default (World Tour) plays Band Hero's, for this call
    # only: GuitarEvent_StarSequenceBonus checks the setting right at its start; a helper puts it back a frame later
    # (so a killed script can't leave it changed). A sound the player picked other than the default stays.
    'Script WoR_HUD_star_sequence_bonus [\n'
    '\t:i if $[4c1beb8d]$$value$ = $WoR_HUD_sp_highway$\n'
    '\t\t:i if (~$[c134dbe2]$ = $[09982fd5]$)\n'
    '\t\t\t:i $change$$[c134dbe2]$ = $[aa840d4f]$\n'
    '\t\t\t:i $spawnscriptnow$$WoR_HUD_awarded_sfx_restore$\n'
    '\t\t:i endif\n'
    '\t:i endif\n'
    '\t:i $WoR_HUD_star_sequence_bonus_orig$ isNull\n'
    '\t:i endfunction\n]\n\n'
    'Script WoR_HUD_awarded_sfx_restore [\n'
    '\t:i $wait$${\n\t\tStructInt 1\n\t\tStructQBKey gameframe\n\t}$\n'
    '\t:i if (~$[c134dbe2]$ = $[aa840d4f]$)\n'
    '\t\t:i $change$$[c134dbe2]$ = $[09982fd5]$\n'
    '\t:i endif\n'
    '\t:i endfunction\n]\n\n'
    'Script WoR_HUD_star_sequence_bonus_orig [\n'
    '\t:i $printf$%s("WoR_HUD: star sequence bonus placeholder ran, plugin swap missing")\n'
    '\t:i endfunction\n]\n\n'
    # placeholders: plugin 1.23 moves the DE scripts' data here (their own bodies never run)
    'Script WoR_HUD_sp_verb_on_orig [\n'
    '\t:i $printf$%s("WoR_HUD: sp verb on placeholder ran, plugin swap missing")\n'
    '\t:i endfunction\n]\n\n'
    'Script WoR_HUD_sp_verb_off_orig [\n'
    '\t:i $printf$%s("WoR_HUD: sp verb off placeholder ran, plugin swap missing")\n'
    '\t:i endfunction\n]\n')


def wor_material_group(name):
    '''WoR's material group holding `name` (ghwor-extract matqb guitar_material), reduced to that one material.
    The fade group's OneShot_ZeroStart technique only exists under AnimatedTexture_UI in the DE, so it becomes the
    DE's UI_Col_Tex_2D (the glow is static anyway).'''
    m = open(os.path.join(paths.WOR_EXTRACT, 'matqb', 'guitar_material.txt'), encoding='utf-8', errors='replace').read()
    i = m.index(f'StructQBKey name = {name}\n')
    g0 = m.rfind('StructHeader', 0, m.rfind('StructStruct base_data', 0, i))
    group = block(m[g0:], 'StructHeader')
    lst = block(group, 'StructArray list')
    e_at = lst.index(f'StructQBKey name = {name}\n')
    entry = block(lst[lst.rfind('StructHeader', 0, e_at):], 'StructHeader')
    group = group.replace(lst, 'StructArray list\n{\nArrayStruct\n[\n' + entry + '\n]\n}', 1)
    if 'StructQBKey template = AnimatedTexture_UI\n' in group:
        return group                                     # the DE has OneShot_ZeroStart / loop under this template
    return group.replace('StructQBKey technique = OneShot_ZeroStart', 'StructQBKey technique = UI_Col_Tex_2D')


def sp_highway_colours():
    '''WoR's Default_SP_FX_Color under the name the DE's port reads (0x4eb4832b).'''
    t = open(os.path.join(paths.WOR_EXTRACT, 'hudqb', 'scripts__guitar__guitar_starpower.txt'), encoding='utf-8', errors='replace').read()
    return block(t, 'SectionStruct Default_SP_FX_Color').replace('SectionStruct Default_SP_FX_Color', 'SectionStruct 0x4eb4832b', 1)


# The DE's 0x97e11003 ("no side meter in this mode") is true in face-off, pro face-off, battle and p1_career, so in
# single-player career the sliding rock needle never got its health widget (user: no needle in career). A mod can't
# redefine a DE script, so this is the same logic under our own name, except that p1_career counts as a normal mode
# while the HUD theme has WoR_HUD_career_meter (only ours does); the plugin (1.22) points 0x97e11003's symbol at it.
CAREER_METER_SCRIPT = ('Script WoR_HUD_career_side_meter [\n'
                       '\t:i if (~$game_mode$ = $p2_faceoff$ OR ~$game_mode$ = $p2_pro_faceoff$ OR ~$game_mode$ = $p2_battle$)\n'
                       '\t\t:i return$true$\n'
                       '\t:i endif\n'
                       # career face-off = a boss battle in p1_career: no rock tube, only the versus meter (user 2026-10-22)
                       '\t:i if (~$boss_battle$ = %i(1))\n'
                       '\t\t:i return$true$\n'
                       '\t:i endif\n'
                       '\t:i if (~$game_mode$ = $p1_career$)\n'
                       '\t\t:i if $[4c1beb8d]$$value$ = $WoR_HUD_career_meter$\n'
                       '\t\t\t:i return$false$\n'
                       '\t\t:i endif\n'
                       '\t\t:i return$true$\n'
                       '\t:i endif\n'
                       '\t:i return$false$\n'
                       '\t:i endfunction\n]\n')


# WoR / GH5's 6th star (user 2026-10-22: deliberate, not a glitch): in quickplay (single and band), hitting the last
# note with 100% notes takes the 5-star badge to 6 with the usual star animation. The DE's star rating dbc9b21e (polled
# every frame by the star meter, guitar_progression) caps at 5; the plugin (1.41) swaps in this wrapper, which returns
# 6 when it already says 5, no note was missed ([454d9e8b], set at song start, cleared by GuitarEvent_MissedNote) and
# every shown player has hit as many notes as both total_notes and max_notes (whichever is the chart's count, that only
# holds on the final note). The meter then animates 5 -> 6 itself (new count above its last shown count).
# Test harness hook (tests/capture_band.py): the DE's [AutoLaunch] only runs for WTDE developers (guitar_startup skips
# it while WTDE_IsUser, cd840670, is true: that needs the devs' babe.face key), so for players the game always boots
# to the title screen. With [WoR_HUD] TestAutoLaunch=1 in GHWTDE.ini (opt-in, set and reverted by the harness), the
# title screen instead runs the DE's own AutoLaunch setup script 0x581325cc with [AutoLaunch] Venue: players, parts,
# bots, difficulty and song from [AutoLaunch], straight into the song. Without the key the title screen is stock.
# The developer check itself is left alone (it also gates the devs' tools).
# the test star power scripts end with the song: the gameplay HUD (hud_root) is gone once it has ended
TEST_SP_STOP = ('\t\t:i if NOT $ScreenElementExists$$id$ = $hud_root$\n'
                '\t\t\t:i $printf$%s("WoR_HUD: test star power stopped, song over")\n'
                '\t\t\t:i return\n'
                '\t\t:i endif\n')
TEST_AUTOLAUNCH_SCRIPT = ('Script WoR_HUD_ui_create_boot_iis [\n'
                          # 2026-10-29 (user: "background still black"): the venue loaded, but the boot screen's intro
                          # camera (ui_boot_iis_camera, started before the jump into the song) stayed on. With the test
                          # key the boot screen is skipped entirely, like the DE's own developer AutoLaunch from startup
                          '\t:i $[e5eb89ff]$$section$ = %s("WoR_HUD")$key$ = %s("TestAutoLaunch")$default$ = %i(0)\n'
                          '\t:i if (%GLOBAL%$value$ = %i(1))\n'
                          '\t\t:i $SpawnScriptLater$$WoR_HUD_test_autolaunch$\n'
                          '\t\t:i return\n'
                          '\t:i endif\n'
                          '\t:i $WoR_HUD_ui_create_boot_iis_orig$ isNull\n'
                          '\t:i endfunction\n]\n\n'
                          'Script WoR_HUD_ui_create_boot_iis_orig [\n'
                          '\t:i $printf$%s("WoR_HUD: boot screen placeholder ran, plugin swap missing")\n'
                          '\t:i endfunction\n]\n\n'
                          'Script WoR_HUD_test_autolaunch [\n'
                          '\t:i $wait$%f(1.0)$seconds$\n'
                          '\t:i $[40f2dacd]$$section$ = %s("AutoLaunch")$key$ = %s("Venue")$default$ = %s("z_norway")\n'
                          '\t:i $printf$%s("WoR_HUD: test autolaunch into %g")$g$ = %GLOBAL%$[3684fc56]$\n'
                          '\t:i $change$$primary_controller_assigned$ = %i(1)\n'
                          # the title screen's intro camera (menu_transitions task_menu_default_anim_in: PlayIGCCam
                          # menu_view_cam) kept running into the song: black venue behind the HUD (2026-10-29)
                          '\t:i $KillCamAnim$$name$ = $menu_view_cam$\n'
                          '\t:i $[581325cc]$$venue_string$ = %GLOBAL%$[3684fc56]$\n'
                          '\t:i endfunction\n]\n\n'
                          # Bot star power (user 2026-10-26: "fix tests to actually use star power, at the same time
                          # when in bands"): the DE's bots never deploy it (player_status bot_star_power stays 0). With
                          # TestAutoLaunch=1, every song's setup_hud (our wrapper) starts one watcher that deploys star
                          # power for every player at once through the DE's own star_power_activate_and_drain (what the
                          # band tutorial and vocals_activate_starpower spawn): when all are ready (band scoring: the
                          # band pool holds a deployment for each), or after 20 s for the ones that are. Not in battle
                          # (its star power is the attacks).
                          'Script WoR_HUD_test_sp_start [\n'
                          '\t:i $[e5eb89ff]$$section$ = %s("WoR_HUD")$key$ = %s("TestAutoLaunch")$default$ = %i(0)\n'
                          '\t:i if (%GLOBAL%$value$ = %i(1))\n'
                          '\t\t:i $KillCamAnim$$name$ = $menu_view_cam$\n'   # the title screen's camera, again in the song
                          # 2026-12-02 (v1 release gate, user: "its CRUCIAL that we test with background on"): the boot
                          # screen's destroy script (ui_destroy_boot_iis) puts the DE's screenfader up (fadetoblack on,
                          # alpha 1, z -100: over the venue, under the HUD); the menus take it down on the normal path,
                          # nothing did on ours, so every bot run drew the venue black. Test runs only
                          '\t\t:i if $ScreenElementExists$$id$ = $screenfader$\n'
                          '\t\t\t:i $printf$%s("WoR_HUD: test: the boot screen fader was still up at the song start, taken down")\n'
                          '\t\t:i else\n'
                          '\t\t\t:i $printf$%s("WoR_HUD: test: no screen fader at the song start")\n'
                          '\t\t:i endif\n'
                          '\t\t:i $fadetoblack$$Off$$time$ = %f(0.0)$no_wait$\n'
                          '\t\t:i $KillSpawnedScript$$id$ = $WoR_HUD_test_sp$\n'
                          '\t\t:i $[e5eb89ff]$$section$ = %s("WoR_HUD")$key$ = %s("TestKaraoke")$default$ = %i(0)\n'
                          '\t\t:i if (%GLOBAL%$value$ = %i(1))\n'
                          '\t\t\t:i $spawnscriptnow$$WoR_HUD_test_karaoke$\n'
                          '\t\t:i endif\n'
                          '\t\t:i $[e5eb89ff]$$section$ = %s("WoR_HUD")$key$ = %s("TestSPStates")$default$ = %i(0)\n'
                          '\t\t:i if (%GLOBAL%$value$ = %i(1))\n'
                          '\t\t\t:i $spawnscriptnow$$WoR_HUD_test_sp_states$$id$ = $WoR_HUD_test_sp$\n'
                          '\t\t:i else\n'
                          '\t\t\t:i $spawnscriptnow$$WoR_HUD_test_sp$$id$ = $WoR_HUD_test_sp$\n'
                          '\t\t:i endif\n'
                          '\t:i endif\n'
                          '\t:i endfunction\n]\n\n'
                          # 2026-10-28 (comparison against WoR footage): [WoR_HUD] TestSPStates=1 replaces the bot watcher
                          # with fixed star power states, so every capture shows the same ones: 25, 45 (charging), 70,
                          # 100 (ready) for 4 s each, then deploy and drain (the DE's star_power_activate_and_drain, like
                          # the band tutorial), repeated. The amounts go to every player and the band pool.
                          'Script WoR_HUD_test_sp_set [\n'
                          '\t:i $GameMode_GetNumPlayersShown$\n'
                          '\t:i $p$ = %i(1)\n'
                          '\t:i while \n'
                          '\t\t:i $getplayerinfo$%GLOBAL%$p$$checksum$\n'
                          '\t\t:i $change$$structurename$ = %GLOBAL%$checksum$$star_power_amount$ = %GLOBAL%$level$\n'
                          '\t\t:i $change$$structurename$ = %GLOBAL%$checksum$$star_power_display_amount$ = %GLOBAL%$level$\n'
                          '\t\t:i %GLOBAL%$p$ = (%GLOBAL%$p$ + %i(1))\n'
                          '\t:i loop_to %GLOBAL%$num_players_shown$\n'
                          '\t:i $change$$structurename$ = $band1_status$$star_power_amount$ = %GLOBAL%$level$\n'
                          '\t:i $change$$structurename$ = $band1_status$$star_power_display_amount$ = %GLOBAL%$level$\n'
                          '\t:i $printf$%s("WoR_HUD: test star power level %l")$l$ = %GLOBAL%$level$\n'
                          '\t:i endfunction\n]\n\n'
                          # 2.13 (user 2026-11-30: karaoke mode, tools/wor_karaoke.py): with [WoR_HUD] TestKaraoke=1
                          # (set and reverted by tests/capture_band.py --karaoke) the karaoke flag is on (the test's
                          # flag wins over the save) and the first song start sets every player's view to static and
                          # restarts the song, as the pause menu's view toggle does (options_change_vocals_highway_view:
                          # set the view, stop sounds, career_restart_song); the restarted song finds the view static
                          # and goes on. The save is restored by the harness.
                          'Script WoR_HUD_test_karaoke [\n'
                          '\t:i $change$$WoR_HUD_karaoke_test$ = %i(1)\n'
                          '\t:i $change$$WoR_HUD_karaoke$ = %i(1)\n'
                          '\t:i $wait$%f(1.0)$seconds$\n'
                          '\t:i $GameMode_GetNumPlayersShown$\n'
                          '\t:i $restart$ = %i(0)\n'
                          '\t:i $p$ = %i(1)\n'
                          '\t:i while \n'
                          '\t\t:i if NOT $playerinfoequals$%GLOBAL%$p$$vocals_highway_view$ = $static$\n'
                          '\t\t\t:i $SetPlayerInfo$%GLOBAL%$p$$vocals_highway_view$ = $static$\n'
                          '\t\t\t:i %GLOBAL%$restart$ = %i(1)\n'
                          '\t\t:i endif\n'
                          '\t\t:i %GLOBAL%$p$ = (%GLOBAL%$p$ + %i(1))\n'
                          '\t:i loop_to %GLOBAL%$num_players_shown$\n'
                          '\t:i if (%GLOBAL%$restart$ = %i(1))\n'
                          '\t\t:i $printf$%s("WoR_HUD: test karaoke: view set, restarting the song")\n'
                          '\t\t:i $GH3_SFX_fail_song_stop_sounds$\n'
                          '\t\t:i $spawnscriptnow$$career_restart_song$\n'
                          '\t:i else\n'
                          '\t\t:i $printf$%s("WoR_HUD: test karaoke: view is static")\n'
                          '\t:i endif\n'
                          '\t:i endfunction\n]\n\n'
                          'Script WoR_HUD_test_sp_states [\n'
                          '\t:i if (~$game_mode$ = $p2_battle$)\n'
                          '\t\t:i return\n'
                          '\t:i endif\n'
                          '\t:i $wait$%f(12.0)$seconds$\n'   # past the song's title card (2026-10-28 run)
                          '\t:i while \n'
                          # 2026-10-29: the loop outlived the song (a 1v run deployed star power while the HUD was
                          # unloading, then crashed in the game's code): stop with the gameplay HUD
                          + TEST_SP_STOP +
                          '\t\t:i $WoR_HUD_test_sp_set$$level$ = %f(25.0)\n'
                          '\t\t:i $wait$%f(4.0)$seconds$\n'
                          '\t\t:i $WoR_HUD_test_sp_set$$level$ = %f(45.0)\n'
                          '\t\t:i $wait$%f(4.0)$seconds$\n'
                          '\t\t:i $WoR_HUD_test_sp_set$$level$ = %f(70.0)\n'
                          '\t\t:i $wait$%f(4.0)$seconds$\n'
                          '\t\t:i $WoR_HUD_test_sp_set$$level$ = %f(85.0)\n'
                          '\t\t:i $wait$%f(4.0)$seconds$\n'
                          + TEST_SP_STOP +
                          '\t\t:i $GameMode_GetNumPlayersShown$\n'
                          '\t\t:i $p$ = %i(1)\n'
                          '\t\t:i while \n'
                          '\t\t\t:i $getplayerinfo$%GLOBAL%$p$$checksum$\n'
                          '\t\t\t:i $getplayerinfo$%GLOBAL%$p$$player$\n'
                          '\t\t\t:i $getplayerinfo$%GLOBAL%$p$$text$\n'
                          '\t\t\t:i $spawnscriptnow$$star_power_activate_and_drain$$params$ = :s{$player_status$ = %GLOBAL%$checksum$$player$ = %GLOBAL%$player$$player_text$ = %GLOBAL%$text$:s}\n'
                          '\t\t\t:i %GLOBAL%$p$ = (%GLOBAL%$p$ + %i(1))\n'
                          '\t\t:i loop_to %GLOBAL%$num_players_shown$\n'
                          '\t\t:i $printf$%s("WoR_HUD: test star power deployed")\n'
                          '\t\t:i $wait$%f(12.0)$seconds$\n'
                          '\t:i loop_to %i(100)\n'
                          '\t:i endfunction\n]\n\n'
                          'Script WoR_HUD_test_sp [\n'
                          '\t:i if (~$game_mode$ = $p2_battle$)\n'
                          '\t\t:i return\n'
                          '\t:i endif\n'
                          '\t:i $printf$%s("WoR_HUD: test star power watcher on")\n'
                          '\t:i $waited$ = %i(0)\n'
                          '\t:i $hud_seen$ = %i(0)\n'
                          '\t:i while \n'
                          '\t\t:i $wait$%f(0.25)$seconds$\n'
                          '\t\t:i if $ScreenElementExists$$id$ = $hud_root$\n'
                          '\t\t\t:i %GLOBAL%$hud_seen$ = %i(1)\n'
                          '\t\t:i elseif (%GLOBAL%$hud_seen$ = %i(1))\n'
                          '\t\t\t:i $printf$%s("WoR_HUD: test star power stopped, song over")\n'
                          '\t\t\t:i return\n'
                          '\t\t:i endif\n'
                          '\t\t:i $GameMode_GetNumPlayersShown$\n'
                          '\t\t:i $ready$ = %i(0)\n'
                          '\t\t:i $active$ = %i(0)\n'
                          '\t\t:i $p$ = %i(1)\n'
                          '\t\t:i while \n'
                          '\t\t\t:i $getplayerinfo$%GLOBAL%$p$$checksum$\n'
                          '\t\t\t:i if (~%GLOBAL%$checksum$->$star_power_used$ = %i(1))\n'
                          '\t\t\t\t:i %GLOBAL%$active$ = (%GLOBAL%$active$ + %i(1))\n'
                          '\t\t\t:i elseif (~%GLOBAL%$checksum$->$star_power_amount$ >= %i(50))\n'
                          '\t\t\t\t:i %GLOBAL%$ready$ = (%GLOBAL%$ready$ + %i(1))\n'
                          '\t\t\t:i endif\n'
                          '\t\t\t:i %GLOBAL%$p$ = (%GLOBAL%$p$ + %i(1))\n'
                          '\t\t:i loop_to %GLOBAL%$num_players_shown$\n'
                          '\t\t:i $go$ = %i(0)\n'
                          '\t\t:i if (%GLOBAL%$active$ = %i(0))\n'
                          '\t\t\t:i if (%GLOBAL%$ready$ = %GLOBAL%$num_players_shown$)\n'
                          '\t\t\t\t:i $go$ = %i(1)\n'
                          '\t\t\t:i endif\n'
                          '\t\t\t:i if ($GameMode_IsBandScoring$)\n'
                          '\t\t\t\t:i if (~$band1_status$->$star_power_amount$ >= (%GLOBAL%$num_players_shown$ * (%f(100.0) / %f(6.0))))\n'
                          '\t\t\t\t\t:i $go$ = %i(1)\n'
                          '\t\t\t\t:i endif\n'
                          '\t\t\t:i endif\n'
                          '\t\t\t:i if (%GLOBAL%$ready$ > %i(0))\n'
                          '\t\t\t\t:i %GLOBAL%$waited$ = (%GLOBAL%$waited$ + %i(1))\n'
                          '\t\t\t\t:i if (%GLOBAL%$waited$ >= %i(80))\n'
                          '\t\t\t\t\t:i $go$ = %i(1)\n'
                          '\t\t\t\t:i endif\n'
                          '\t\t\t:i endif\n'
                          '\t\t:i endif\n'
                          '\t\t:i if (%GLOBAL%$go$ = %i(1))\n'
                          '\t\t\t:i $printf$%s("WoR_HUD: test star power, %r of %n players ready")$r$ = %GLOBAL%$ready$$n$ = %GLOBAL%$num_players_shown$\n'
                          '\t\t\t:i $p$ = %i(1)\n'
                          '\t\t\t:i while \n'
                          '\t\t\t\t:i $getplayerinfo$%GLOBAL%$p$$checksum$\n'
                          '\t\t\t\t:i $getplayerinfo$%GLOBAL%$p$$player$\n'
                          '\t\t\t\t:i $getplayerinfo$%GLOBAL%$p$$text$\n'
                          '\t\t\t\t:i $fire$ = %i(0)\n'
                          '\t\t\t\t:i if (~%GLOBAL%$checksum$->$star_power_amount$ >= %i(50))\n'
                          '\t\t\t\t\t:i $fire$ = %i(1)\n'
                          '\t\t\t\t:i endif\n'
                          '\t\t\t\t:i if ($GameMode_IsBandScoring$)\n'
                          '\t\t\t\t\t:i $fire$ = %i(1)\n'
                          '\t\t\t\t:i endif\n'
                          '\t\t\t\t:i if (%GLOBAL%$fire$ = %i(1))\n'
                          '\t\t\t\t\t:i $spawnscriptnow$$star_power_activate_and_drain$$params$ = :s{$player_status$ = %GLOBAL%$checksum$$player$ = %GLOBAL%$player$$player_text$ = %GLOBAL%$text$:s}\n'
                          '\t\t\t\t:i endif\n'
                          '\t\t\t\t:i %GLOBAL%$p$ = (%GLOBAL%$p$ + %i(1))\n'
                          '\t\t\t:i loop_to %GLOBAL%$num_players_shown$\n'
                          '\t\t\t:i $waited$ = %i(0)\n'
                          '\t\t\t:i $wait$%f(2.0)$seconds$\n'
                          '\t\t:i endif\n'
                          '\t:i loop_to \n'
                          '\t:i endfunction\n]\n')


# Practice from a band song (user 2026-10-27, debug.txt): ui_init_play_song's guitar_force_unload_anim_paks flushes the
# band's animation paks while the band still holds L_DRUM_Loops_Standard_anims (handle band_anim_pak), and
# mpm_flush_pak's scriptassert "There are active handles to %p!" stops the game. The plugin (1.61) swaps in this
# copy, which flushes the same links but skips (and logs) a pak that still has handles; it stays loaded until the next
# flush. Every theme: a crash guard, not a look.
PRACTICE_GUARD_SCRIPT = (
    'Script WoR_HUD_force_unload_anim_paks [\n'
    '\t:i $WoR_HUD_flush_free_paks$$checksum$ = $Anim_Loop_DRUM_Pakman_Links$\n'
    '\t:i $WoR_HUD_flush_free_paks$$checksum$ = $Anim_Loop_GUIT_SINGER_Pakman_Links$\n'
    '\t:i if NOT $GotParam$$not_wli$\n'
    '\t\t:i $WoR_HUD_flush_free_paks$$checksum$ = $Anim_Intro_Win_Pakman_Links$\n'
    '\t\t:i $WoR_HUD_flush_free_paks$$checksum$ = $Anim_Lose_Pakman_Links$\n'
    '\t\t:i $WoR_HUD_flush_free_paks$$checksum$ = $Anim_StarPower_Pakman_Links$\n'
    '\t:i endif\n'
    '\t:i endfunction\n]\n\n'
    # the DE's mpm_flush_all_paks_eachlink, with mpm_has_no_handles checked before each flush
    'Script WoR_HUD_flush_free_paks [\n'
    '\t:i $maps_array$ = ((~$mpm_state$)->%GLOBAL%$checksum$->$maps$)\n'
    '\t:i $i$ = %i(0)\n'
    '\t:i $GetArraySize$%GLOBAL%$maps_array$\n'
    '\t:i if (%GLOBAL%$array_size$ > %i(0))\n'
    '\t\t:i while \n'
    '\t\t\t:i $entry$ = (%GLOBAL%$maps_array$:a{%GLOBAL%$i$:a})\n'
    '\t\t\t:i if NOT ((%GLOBAL%$entry$->$pak$) = $None$)\n'
    '\t\t\t\t:i if $mpm_has_no_handles$$map_entry$ = %GLOBAL%$entry$\n'
    '\t\t\t\t\t:i $mpm_flush_pak$$pak$ = (%GLOBAL%$entry$->$pak$)$links$ = %GLOBAL%$checksum$$async$ = %i(0)\n'
    '\t\t\t\t:i else \n'
    '\t\t\t\t\t:i $printf$%s("WoR_HUD: anim pak %p still held, not flushed, practice crash guard")$p$ = (%GLOBAL%$entry$->$pak$)\n'
    '\t\t\t\t:i endif\n'
    '\t\t\t:i endif\n'
    '\t\t\t:i $i$ = (%GLOBAL%$i$ + %i(1))\n'
    '\t\t:i loop_to %GLOBAL%$array_size$\n'
    '\t:i endif\n'
    '\t:i endfunction\n]\n\n'
    # Practice crash 2 (user 2026-11-09: "it happens solely when switching from normal quickplay directly to
    # practice"; Logs\debug.txt + WER dump in tests/results/practice-crash-20261109): pause menu -> Practice never runs
    # kill_gem_scroller (the song-end path does, WoR's gameplay exit does too), so the paused song's HUD is still up
    # when start_song's Load_Venue runs gemthemes_unload_paks. Our border / SP / You Rock textures ride in the gem paks
    # (build_border_gempak), so the next frame drew a live 2D sprite on a freed texture: access violation in
    # d3d9.dll (null + 8) under the 2D sprite draw. start_song kills the scroller right AFTER Load_Venue anyway; with
    # the HUD still up this does it right before (plugin 1.99 swaps Load_Venue). Every theme: a crash guard.
    'Script WoR_HUD_Load_Venue [\n'
    '\t:i if $ScreenElementExists$$id$ = $hud_root$\n'
    '\t\t:i $printf$%s("WoR_HUD: HUD still up at Load_Venue, killing the gem scroller first, practice crash guard 2")\n'
    '\t\t:i $kill_gem_scroller$\n'
    '\t:i endif\n'
    '\t:i $WoR_HUD_Load_Venue_orig$ isNull\n'
    '\t:i endfunction\n]\n\n'
    # the swap saves the DE's Load_Venue here; it must exist as a script or the plugin skips the swap (1.99 first build)
    'Script WoR_HUD_Load_Venue_orig [\n'
    '\t:i $printf$%s("WoR_HUD: Load_Venue placeholder ran, plugin swap missing")\n'
    '\t:i endfunction\n]\n')


# Star-earned sparks with more than one player: the DE's HUD_animate_star_meter_flames_spawn runs d1be6858 instead of
# Star_Meter_Sparks01, and d1be6858's textures (798997a8, note_explode_*) are not in our theme pak (user 2026-10-22:
# MISSING TEXTURE boxes around the band star). With our theme it runs the 1-player sparks (same effect as quickplay);
# other themes keep the DE's. Plugin 1.43 swaps d1be6858.
STAR_SPARKS_SCRIPT = ('Script WoR_HUD_star_sparks_mp [\n'
                      '\t:i if $[4c1beb8d]$$value$ = $WoR_HUD_sixth_star$\n'
                      '\t\t:i $Star_Meter_Sparks01$ isNull\n'
                      '\t:i else \n'
                      '\t\t:i $WoR_HUD_star_sparks_mp_orig$ isNull\n'
                      '\t:i endif\n'
                      '\t:i endfunction\n]\n\n'
                      'Script WoR_HUD_star_sparks_mp_orig [\n'
                      '\t:i $printf$%s("WoR_HUD: band star sparks placeholder ran, plugin swap missing")\n'
                      '\t:i endfunction\n]\n')


SIXTH_STAR_SCRIPT = ('Script WoR_HUD_star_rating [\n'
                     '\t:i $WoR_HUD_star_rating_orig$ isNull\n'
                     '\t:i $stars$ = %GLOBAL%$[a59e86b4]$\n'
                     '\t:i $progress$ = %GLOBAL%$[fcd2f8a1]$\n'
                     '\t:i if (%GLOBAL%$stars$ = %i(5))\n'
                     '\t\t:i if $[4c1beb8d]$$value$ = $WoR_HUD_sixth_star$\n'
                     '\t\t\t:i $gamemode_gettype$\n'
                     # 2026-10-30 band run (all bots, 5 stars to the end): one line the first time 5 stars show
                     '\t\t\t:i if (~$WoR_HUD_6th_seen$ = %i(0))\n'
                     '\t\t\t\t:i $change$$WoR_HUD_6th_seen$ = %i(1)\n'
                     '\t\t\t\t:i $printf$%s("WoR_HUD: 6th star check: type %t, no-miss flag %f")$t$ = %GLOBAL%$type$$f$ = (~$[454d9e8b]$)\n'
                     '\t\t\t:i endif\n'
                     '\t\t\t:i if (%GLOBAL%$type$ = $quickplay$)\n'
                     '\t\t\t\t:i if (~$[454d9e8b]$ = %i(1))\n'
                     '\t\t\t\t\t:i $GameMode_GetNumPlayersShown$\n'
                     '\t\t\t\t\t:i $all_hit$ = %i(1)\n'
                     '\t\t\t\t\t:i $any_done$ = %i(0)\n'
                     '\t\t\t\t\t:i $player$ = %i(1)\n'
                     '\t\t\t\t\t:i while \n'
                     # 2026-10-30: a vocalist's note counts aren't instrument notes; the no-miss flag covers them
                     '\t\t\t\t\t\t:i if NOT $playerinfoequals$%GLOBAL%$player$$part$ = $Vocals$\n'
                     '\t\t\t\t\t\t\t:i $getplayerinfo$%GLOBAL%$player$$notes_hit$\n'
                     '\t\t\t\t\t\t\t:i $getplayerinfo$%GLOBAL%$player$$total_notes$\n'
                     '\t\t\t\t\t\t\t:i $getplayerinfo$%GLOBAL%$player$$max_notes$\n'
                     '\t\t\t\t\t\t\t:i if (%GLOBAL%$notes_hit$ < %i(1))\n'
                     '\t\t\t\t\t\t\t\t:i $all_hit$ = %i(0)\n'
                     '\t\t\t\t\t\t\t:i endif\n'
                     '\t\t\t\t\t\t\t:i if NOT (%GLOBAL%$notes_hit$ = %GLOBAL%$total_notes$)\n'
                     '\t\t\t\t\t\t\t\t:i $all_hit$ = %i(0)\n'
                     '\t\t\t\t\t\t\t:i endif\n'
                     '\t\t\t\t\t\t\t:i if NOT (%GLOBAL%$notes_hit$ = %GLOBAL%$max_notes$)\n'
                     '\t\t\t\t\t\t\t\t:i $all_hit$ = %i(0)\n'
                     '\t\t\t\t\t\t\t:i else \n'
                     '\t\t\t\t\t\t\t\t:i $any_done$ = %i(1)\n'
                     '\t\t\t\t\t\t\t:i endif\n'
                     '\t\t\t\t\t\t:i endif\n'
                     '\t\t\t\t\t\t:i %GLOBAL%$player$ = (%GLOBAL%$player$ + %i(1))\n'
                     '\t\t\t\t\t:i loop_to %GLOBAL%$num_players_shown$\n'
                     # some player is through the chart but the check still fails: say why, a few times
                     '\t\t\t\t\t:i if (%GLOBAL%$all_hit$ = %i(0))\n'
                     '\t\t\t\t\t\t:i if (%GLOBAL%$any_done$ = %i(1))\n'
                     '\t\t\t\t\t\t\t:i if (~$WoR_HUD_6th_dbg$ < %i(3))\n'
                     '\t\t\t\t\t\t\t\t:i $change$$WoR_HUD_6th_dbg$ = (~$WoR_HUD_6th_dbg$ + %i(1))\n'
                     '\t\t\t\t\t\t\t\t:i $player$ = %i(1)\n'
                     '\t\t\t\t\t\t\t\t:i while \n'
                     '\t\t\t\t\t\t\t\t\t:i $getplayerinfo$%GLOBAL%$player$$notes_hit$\n'
                     '\t\t\t\t\t\t\t\t\t:i $getplayerinfo$%GLOBAL%$player$$total_notes$\n'
                     '\t\t\t\t\t\t\t\t\t:i $getplayerinfo$%GLOBAL%$player$$max_notes$\n'
                     '\t\t\t\t\t\t\t\t\t:i $printf$%s("WoR_HUD: 6th star player %p: hit %h, total %t, max %m")$p$ = %GLOBAL%$player$'
                     '$h$ = %GLOBAL%$notes_hit$$t$ = %GLOBAL%$total_notes$$m$ = %GLOBAL%$max_notes$\n'
                     '\t\t\t\t\t\t\t\t\t:i %GLOBAL%$player$ = (%GLOBAL%$player$ + %i(1))\n'
                     '\t\t\t\t\t\t\t\t:i loop_to %GLOBAL%$num_players_shown$\n'
                     '\t\t\t\t\t\t\t:i endif\n'
                     '\t\t\t\t\t\t:i endif\n'
                     '\t\t\t\t\t:i endif\n'
                     '\t\t\t\t\t:i if (%GLOBAL%$all_hit$ = %i(1))\n'
                     '\t\t\t\t\t\t:i $stars$ = %i(6)\n'
                     '\t\t\t\t\t\t:i $progress$ = %f(1.0)\n'
                     '\t\t\t\t\t:i endif\n'
                     '\t\t\t\t:i endif\n'
                     '\t\t\t:i endif\n'
                     '\t\t:i endif\n'
                     '\t:i endif\n'
                     '\t:i return$[a59e86b4]$ = %GLOBAL%$stars$$[fcd2f8a1]$ = %GLOBAL%$progress$\n'
                     '\t:i endfunction\n]\n\n'
                     # placeholder: the plugin moves the DE script's data here
                     'Script WoR_HUD_star_rating_orig [\n'
                     '\t:i $printf$%s("WoR_HUD: star rating placeholder ran, plugin swap missing")\n'
                     '\t:i return$[a59e86b4]$ = %i(0)$[fcd2f8a1]$ = %f(0.0)\n'
                     '\t:i endfunction\n]\n\n'
                     'SectionInteger WoR_HUD_6th_seen 0\n\n'
                     'SectionInteger WoR_HUD_6th_dbg 0\n')

def needle_script(work):
    """The DE's rock needle script (0x3205f550, tb.pak) as WoR_HUD_side_meter_needle: with the WoR HUD theme (its own
    flag WoR_HUD_career_meter) one non-vocal player gets wor_1g.needle_knots(); otherwise the DE's path. The plugin
    points 0x3205f550's symbol at it."""
    _, qb = extract_decompile(os.path.join(GAME, 'DATA', 'PAK', 'tb.pak.xen'), work, only={'0x29ebe78e.qb.xen'})
    text = next(v for k, v in qb.items() if k.endswith('0x29ebe78e.qb.xen')).replace('\r\n', '\n')
    i = text.index('Script 0x3205f550 ')
    j = text.index('\n]\n', i) + 2
    sc = text[i:j]
    sc = sc[:sc.index('[')].replace('Script 0x3205f550 babeface ', 'Script WoR_HUD_side_meter_needle ') + sc[sc.index('['):]
    a = ':i $pos_range$ = :a{%vec2(0.0,0.0)%vec2(11.0,-24.0)%vec2(28.0,-57.0)%vec2(41.0,-80.0):a}\n'
    assert sc.count(a) == 1, 'needle script: 1-player path changed'
    pts = ''.join(f'%vec2({x:.3f},{y:.3f})' for x, y in wor_1g.needle_knots())
    k = sc.index(a) + len(a)
    ind = sc[sc.rindex('\n', 0, sc.index(a)) + 1:sc.index(a)]
    sc = (sc[:k] + f'{ind}:i if $[4c1beb8d]$$value$ = $WoR_HUD_career_meter$\n{ind}\t:i $pos_range$ = :a{{{pts}:a}}\n'
          f'{ind}:i endif\n' + sc[k:])
    return sc


DARK_K = 0.58         # colour multiplier for the highway's metal (user-approved mock verify/mock_metal_v021.png)
# Highway metal materials (scripts/guitar/guitar_material.qb): border, fret bars, strikeline neck and silver cups.
# Coloured ring edges (col_now_*_dark), lit caps and gems are left alone.
DARK_MATERIALS = ['sys_sidebar2D_sys_sidebar2D', 'sys_fretbar_large_sys_fretbar_large',
                  'sys_fretbar_medium_sys_fretbar_medium', 'sys_fretbar_small_sys_fretbar_small', 'Mat_NB_Neck']
# Drum fill / freeform sections: WoR draws a purple line there (an AudioVisualize av_preset, og_highway_drum_freeform:
# RGB 147,0,255, additive), which the DE engine lacks; the DE's own scrolling Drum_fill streaks get WoR's purple
# instead (DE colour (1, 1, 1, 0.3)). None = DE white. Mock: docs/mocks/mock_drumfill_v1.jpg; user 2026-10-26: "purple
# color on the current DE line works for now" (the mock's strong variant, closest to WoR's solid line; soft = 0.5)
DRUM_FILL_MATERIALS = ['mat_drum_fill', 'mat_drum_fill2']
DRUM_FILL_RGBA = (0.58, 0.0, 1.0, 0.8)
DARK_PATTERNS = []   # v0.24: strikeline cups untouched (their chrome ring already matches GH5)


def _brace_span(text, i):
    """(start of '{', end+1) of the brace block that opens at or after i."""
    j = text.index('{', i)
    depth = 0
    for k in range(j, len(text)):
        depth += {'{': 1, '}': -1}.get(text[k], 0)
        if depth == 0:
            return j, k + 1
    raise ValueError(i)


def darken_materials(arr, k):
    """Give each DARK material a grey m_psPass0MaterialColor (replacing its colour, or adding one)."""
    return recolour_materials(arr, DARK_MATERIALS, (k, k, k, 1.0), DARK_PATTERNS)


def recolour_materials(arr, names, rgba, patterns=()):
    """Give each named material the m_psPass0MaterialColor rgba (replacing its colour, or adding one)."""
    vec = ('StructArray vectorproperty\n{\n\tArrayFloat\n\t[\n' + ''.join(f'\t\t{v:.6f}\n' for v in rgba) + '\t]\n}')
    names = set(names)
    found = []
    out, pos = [], 0
    for m in re.finditer(r'StructQBKey name = (\S+)\s*\n\s*StructArray materialprops', arr):
        name = m.group(1)
        if name not in names and not any(re.fullmatch(p, name) for p in patterns):
            continue
        a, b = _brace_span(arr, m.end())
        props = arr[a:b]
        col = re.search(r'(?i)StructQBKey name = m_pspass0materialcolor\s*\n\s*(StructQBString vectorproperty = \S+|StructArray vectorproperty\s*\{.*?\]\s*\})', props, re.S)
        if col:
            props = props[:col.start(1)] + vec + props[col.end(1):]
        else:
            r = props.rindex(']')
            props = props[:r] + 'StructHeader\n{\nStructQBKey name = m_psPass0MaterialColor\n' + vec + '\n}\n' + props[r:]
        out.append(arr[pos:a] + props)
        pos = b
        found.append(name)
    out.append(arr[pos:])
    return ''.join(out), found


def dark_metal_sections(work):
    """Darker highway metal (border, fret bars, strikeline neck and cups) for every theme, like GH5. Data only: the
    game builds its in-game materials at song start from two global arrays in guitar_material.qb; the mod replaces
    them (tb.pak, the DE version) with copies whose metal materials carry a grey colour multiplier.
    Returns (script lines for WoR_HUD_Load, sections)."""
    _, qb = extract_decompile(os.path.join(GAME, 'DATA', 'PAK', 'tb.pak.xen'), work, only={'guitar_material.qb.xen'})   # the DE's own version
    text = next(v for kk, v in qb.items() if kk.endswith('guitar_material.qb.xen'))
    secs, all_found = [], []
    for key, new in (('0x345d04a2', 'WoR_DarkMetal_mats_a'), ('af201180', 'WoR_DarkMetal_mats_b')):
        arr = block(text, f'SectionArray {key}')
        arr, found = darken_materials(arr, DARK_K)
        all_found += found
        if DRUM_FILL_RGBA:
            arr, _ = recolour_materials(arr, DRUM_FILL_MATERIALS, DRUM_FILL_RGBA)
        if key == '0x345d04a2':
            for name in SP_HIGHWAY_MATERIALS + wor_yourock.MATERIALS + wor_yourock.GLOW_MATS + (wor_vocals.STAR_MAT, SP_SIDE_MAT):
                assert f'StructQBKey name = {name}\n' not in text, f'{name} already in the DE materials'
            groups = ''.join(wor_material_group(n) + '\n' for n in SP_HIGHWAY_MATERIALS + wor_yourock.MATERIALS)
            groups += sp_side_material_group() + '\n'          # 2.16 (polish 4.19): the rails' glow, cut outside them
            # the YOU ROCK glow's static one-cell materials, built on WoR's spark material (tools/wor_yourock.py)
            spark = wor_material_group('sys_Particle_Spark01_sys_Particle_Spark01')
            groups += ''.join(g + '\n' for g in wor_yourock.material_groups(spark))
            # the vocal star power comet's spinning star (WoR's Star03, tools/wor_vocals.py STAR_MAT)
            groups += wor_vocals.star_material_group(spark) + '\n'
            end = arr.rindex(']')
            arr = arr[:end] + groups + arr[end:]
        secs.append(arr.replace(f'SectionArray {key}', f'SectionArray {new}', 1))
    missing = [n for n in DARK_MATERIALS if n not in all_found]
    assert not missing and len(all_found) == len(DARK_MATERIALS), ('dark metal materials not found', missing, len(all_found))
    load = (f'\t:i $printf$%s("WoR_HUD: darker highway metal, {len(all_found)} materials")\n'
            '\t:i $change$$[345d04a2]$ = (~$WoR_DarkMetal_mats_a$)\n'
            '\t:i $change$$[af201180]$ = (~$WoR_DarkMetal_mats_b$)\n')
    return load, secs


# The DE's fonts lack some ASCII glyphs (the double quote in almost all of them; parentheses, underscore, hyphen,
# semicolon, exclamation mark, ampersand in some), shown as boxes in the mod list: descriptions use only these.
MOD_INI_CHARS = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ,.:/')
MOD_DESCRIPTION = ('Adds Guitar Hero: Warriors of Rock to the HUD, helper pill, loading screen, menu popup, pause menu '
                   'and You Rock themes: GH5 / WoR style HUD with no in play messages, and the highway metal darkened '
                   'like GH5.')


def mod_ini(name, description, version):
    """[ModInfo] block; name and description are checked against MOD_INI_CHARS."""
    for text in (name, description):
        bad = sorted(set(text) - MOD_INI_CHARS)
        assert not bad, f'mod ini text has characters the DE fonts lack: {bad} in {text!r}'
    return f'[ModInfo]\nName={name}\nDescription={description}\nAuthor=WitchDoctoR\nVersion={version}\n'


def menu_music():
    """The menu music mods (tools/wor_menu_music.py): the collection (installed here) and the WoR-only one (released,
    shipped in the package), built once into build/menu_music (~200 MB of audio, ~1 minute): rebuilt only when the
    tool changes. Returns (collection folder, WoR-only folder)."""
    root = os.path.join(ROOT, 'build', 'menu_music')
    mods = tuple(os.path.join(root, spec[0]) for spec in (wor_menu_music.COLLECTION, wor_menu_music.WOR_MOD))
    stamp = os.path.join(root, 'tool.sha1')
    tool = hashlib.sha1(open(wor_menu_music.__file__, 'rb').read()).hexdigest()
    if not (os.path.exists(stamp) and open(stamp).read() == tool and all(os.path.isdir(m) for m in mods)):
        shutil.rmtree(root, ignore_errors=True)
        os.makedirs(root)
        wor_menu_music.build(root)
        open(stamp, 'w').write(tool)
    return mods


def build_ui_pak(extra=()):
    """wor_hud_ui.pak (tools/wor_ui.py): WoR helper pill caps and the WoR loading screen, loaded at mod load, plus
    `extra` (DXT5 HUD textures too big for the theme pak's 4 MiB: the star power plasma frames)."""
    src = os.path.join(ROOT, 'build', 'pak_src', wor_ui.UI_PAK)
    shutil.rmtree(src, ignore_errors=True)
    os.makedirs(src)
    pngs = wor_ui.pill_images(src) + wor_menus.images(src) + wor_yourock.ui_images(src)
    if extra:
        run(['node', os.path.join(TOOLS, 'png2img.js'), src, *extra], TOOLS)
    art = os.path.join(src, wor_ui.LOAD_TEX + '.png')
    wor_ui.loading_art().save(art)
    pngs.append(art)
    for k, im in enumerate(wor_ui.wheel_frames()):
        wheel = os.path.join(src, f'{wor_ui.WHEEL_TEX}{k}.png')
        im.save(wheel)
        pngs.append(wheel)
    for k, im in enumerate(wor_ui.plate_frames()):
        plate = os.path.join(src, f'{wor_ui.PLATE_TEX}{k}.png')
        im.save(plate)
        pngs.append(plate)
    for p in pngs:
        shutil.copy(p, os.path.join(ROOT, 'build', 'preview'))
    run(['node', os.path.join(TOOLS, 'png2img.js'), f'--raw={wor_ui.RAW_TEX}', src, *pngs], TOOLS)
    for p in pngs:
        os.remove(p)                                   # only the .img.xen files go into the pak
    wor_font.convert(wor_ui.PILL_FONT_SRC, os.path.join(src, wor_ui.PILL_FONT + '.fnt.xen'))
    wor_font.convert(wor_menus.TITLE_FONT_SRC, os.path.join(src, wor_menus.TITLE_FONT + '.fnt.xen'))
    out = os.path.join(OUT, f'{wor_ui.UI_PAK}.pak.xen')
    wor_yourock.you_rock_sound(src)
    sdk('createpak', src, '-out', out, cwd=os.path.dirname(SDK))
    assert os.path.exists(out), 'createpak failed (UI pak)'
    print('built', out, '|', len(pngs), 'textures + font', wor_ui.PILL_FONT)


def build_border_gempak(work):
    """The border-carrying copy of every stock gem pak (wor_1g.BORDER_GEM_PAKS)."""
    for _, src, dst, bolt in wor_1g.BORDER_GEM_PAKS:
        build_border_gempak_one(work, src, dst, bolt)


def build_border_gempak_one(work, src_name, dst_name, with_bolt):
    """WoR's highway border (z_in_game basic_gems 388dd606, decoded from the Xbox dictionary) added to a copy of the
    DE's WoR gem pak. The game reads the HUD theme's border texture (key 18f90ff6) BEFORE the theme pak loads but
    AFTER the gem theme's pak, so the texture rides in the gem pak, which the mod repoints (pak links af130dc4) to
    this copy. Every original record and DDS stays byte-identical (tools/texdict.py round-trips the original)."""
    import struct
    d = open(os.path.join(GAME, 'DATA', 'PAK', src_name + '.pak.xen'), 'rb').read()
    typ, off, size = struct.unpack('>III', d[0:12])
    assert typ == 0x8bfa5e8e and off == 0x1000, f'unexpected {src_name} layout'
    recs = texdict.parse(d[off:off + size])
    assert texdict.build(recs) == d[off:off + size], 'tex dict round trip failed'
    tdir = os.path.join(work, 'border_tex_' + src_name)
    os.makedirs(tdir, exist_ok=True)
    png = os.path.join(tdir, wor_1g.BORDER_TEX_NAME + '.png')
    shutil.copy(wor_1g.BORDER_SRC, png)
    run(['node', os.path.join(TOOLS, 'png2img.js'), tdir, png], TOOLS)
    img = open(os.path.join(tdir, wor_1g.BORDER_TEX_NAME + '.img.xen'), 'rb').read()
    recs.append(texdict.record(int(qbkey(wor_1g.BORDER_TEX_NAME), 16), img[img.index(b'DDS '):]))
    # WoR's highway star power effect textures (SP_HIGHWAY_TEXTURES), keyed like the DE's highway textures
    for key, src_png in SP_HIGHWAY_TEXTURES + tuple(wor_yourock.texture_pngs()) + tuple(wor_vocals.star_texture_pngs(tdir)) + \
            ((sp_side_key(), sp_side_glow_png(tdir)),):
        png_k = os.path.join(tdir, f'sphwy_{key:08x}.png')
        shutil.copy(src_png, png_k)
        run(['node', os.path.join(TOOLS, 'png2img.js'), tdir, png_k], TOOLS)
        kimg = open(os.path.join(tdir, f'sphwy_{key:08x}.img.xen'), 'rb').read()
        recs = [r for r in recs if r['checksum'] != key]
        recs.append(texdict.record(key, kimg[kimg.index(b'DDS '):]))
    if with_bolt:
        # the star power strike on the gems: WoR's Tesla arc under the stock bolt texture's key (see wor_1g.BOLT_KEY)
        bolt = os.path.join(tdir, 'WoR_HUD_bolt.png')
        wor_art.bolt_sheet(wor_1g.BOLT_SRC, bolt)
        run(['node', os.path.join(TOOLS, 'png2img.js'), tdir, bolt], TOOLS)
        bimg = open(os.path.join(tdir, 'WoR_HUD_bolt.img.xen'), 'rb').read()
        recs = [r for r in recs if r['checksum'] != wor_1g.BOLT_KEY]
        recs.append(texdict.record(wor_1g.BOLT_KEY, bimg[bimg.index(b'DDS '):]))
    tex = texdict.build(recs)
    short = int(qbkey(dst_name), 16)
    full = struct.unpack('>I', d[16:20])[0]
    lt = list(struct.unpack('>8I', d[32:64]))
    last_data = d[32 + lt[1]:32 + lt[1] + lt[2]]
    last_off = (0x1000 + len(tex) + 15) & ~15
    lt[1] = last_off - 32
    lt[5] = short
    out = bytearray(0x1000)
    out[0:32] = struct.pack('>8I', typ, 0x1000, len(tex), 0, full, short, 0, 0)
    out[32:64] = struct.pack('>8I', *lt)
    out += tex
    out += b'\0' * (last_off - len(out))
    out += last_data
    out += b'\0' * ((-len(out)) % 0x1000)
    dst = os.path.join(OUT, dst_name + '.pak.xen')
    open(dst, 'wb').write(bytes(out))
    print('built', dst, '|', len(recs), 'textures (+ ' + wor_1g.BORDER_TEX_NAME + ')')


def package():
    """ONE Nexus-style drop-in archive mirroring the game folder: installing is "extract into the folder with
    GHWT_Definitive.exe", uninstalling is deleting the listed files. No scripts, no ini edits."""
    dist = os.path.join(ROOT, 'dist')
    shutil.rmtree(dist, ignore_errors=True)
    main = os.path.join(dist, f'GH5-WoR_HUD_{VERSION}')
    # the HUD theme (DE mod folder + its theme pak and border gem pak)
    shutil.copytree(OUT, os.path.join(main, 'DATA', 'MODS', MOD_NAME), ignore=shutil.ignore_patterns('*.txt', '*.pak.xen'))
    os.makedirs(os.path.join(main, 'DATA', 'PAK'))
    shutil.copy(os.path.join(OUT, f'{PAK_NAME}.pak.xen'), os.path.join(main, 'DATA', 'PAK'))
    for _, _, gem_pak, _ in wor_1g.BORDER_GEM_PAKS:
        shutil.copy(os.path.join(OUT, gem_pak + '.pak.xen'), os.path.join(main, 'DATA', 'PAK'))
    shutil.copy(os.path.join(OUT, f'{wor_ui.UI_PAK}.pak.xen'), os.path.join(main, 'DATA', 'PAK'))
    # (menu music is NOT shipped since 0.48: All Main Menu Music has its own release; the README recommends it)
    # HUD fixes plugin (smooth star power, streak lights, ...) + its loader (Ultimate ASI Loader, MIT, as dinput8.dll)
    shutil.copy(os.path.join(ROOT, 'plugin', 'build', 'wor_hud_fixes.asi'), main)
    shutil.copy(paths.ASI_LOADER, os.path.join(main, 'dinput8.dll'))
    # GHWT:DE Ultrawide Fix 1.2 ships with the HUD mod (built in its own repo): an ASI plugin next to ours
    shutil.copy(os.path.join(ULTRAWIDE_DIR, 'build', 'ghwtde_ultrawide.asi'), main)
    shutil.copy(os.path.join(ULTRAWIDE_DIR, 'ghwtde_ultrawide.ini'), main)
    shutil.copy(os.path.join(RESHADE_DIR, 'THIRD_PARTY_LICENSES.txt'), main)
    # OPTIONAL folder (requirement for the WoR look, not for the HUD): ReShade (d3d9.dll) + the WoR preset + the
    # background-only add-on and its GH5 tone shader; its contents also go next to GHWT_Definitive.exe
    opt = os.path.join(main, 'Optional - ReShade (WoR shaders)')
    os.makedirs(opt)
    shutil.copy(os.path.join(paths.RESHADE, 'd3d9.dll'), opt)
    for f in ('ReShade.ini', 'GHWoRHudModPreset.ini'):
        shutil.copy(os.path.join(RESHADE_DIR, f), opt)
    shutil.copytree(os.path.join(RESHADE_DIR, 'reshade-shaders'), os.path.join(opt, 'reshade-shaders'))
    shutil.copy(GH5_GRADE, os.path.join(opt, 'reshade-shaders', 'Shaders'))
    shutil.copy(BGFX_ADDON, opt)
    shutil.copy(os.path.join(ROOT, 'extras', 'README_main.txt'), os.path.join(main, 'README - GH5-WoR HUD.txt'))
    shutil.make_archive(main, 'zip', main)
    print('packaged:', os.path.basename(main) + '.zip')


if __name__ == '__main__':
    main()
