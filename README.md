# GH5 / Warriors of Rock HUD for GHWT: Definitive Edition

By WitchDoctoR.

A HUD theme for *Guitar Hero World Tour: Definitive Edition* (a DE mod plus a small ASI plugin) that rebuilds the Guitar Hero 5 /
Warriors of Rock gameplay HUD from the games' own art: rock meter and star power tubes on the WoR highway border,
WoR's score box, multiplier and star power, the WoR vocal highway, and WoR's menus, popups, pause, loading screen
and YOU ROCK. Single player, band, face-off, pro face-off and battle. It adds "Guitar Hero: Warriors of Rock" to the
DE's HUD Theme (and menu theme) options; nothing in the game is overwritten. The GHWT:DE Ultrawide Fix is included.

## Download

Latest: **[releases/GH5-WoR_HUD_1.0.zip](releases/GH5-WoR_HUD_1.0.zip)** (also on the
[Releases page](https://github.com/jgoa156/ghwtde-gh5wor-hud-mod/releases); notes in
[docs/RELEASE_NOTES.md](docs/RELEASE_NOTES.md)). Extract into the game folder. Recommended alongside it (separate):
[All Main Menu Music](https://github.com/jgoa156/ghwtde-all-main-menu-music).

## What ships (one Nexus drop-in zip, built by `python build.py --package`)

**Requirement:** ReShade 6.x (32-bit, D3D9) for the WoR shader look; the HUD works without it. A copy ships in
the zip's optional folder.

| Part | Installs into the game folder | Notes |
|---|---|---|
| HUD theme | `DATA\MODS\WoR_HUD\`, `DATA\PAK\hud_ghwor.pak.xen`, `DATA\PAK\wor_hud_ui.pak.xen`, `DATA\PAK\gems_{ghwor,ghwt,gh3,flat}_hud.pak.xen` | HUD Theme = Warriors of Rock (no in-play messages, darker highway metal); the WoR highway border with every stock gem theme; WoR menu themes |
| HUD fixes | `dinput8.dll` (Ultimate ASI Loader), `wor_hud_fixes.asi` | star power look, rock needle, score commas, vocals, multiplayer / battle pieces, WoR menus / popups / pause / YOU ROCK, crash and practice fixes |
| Ultrawide Fix | `ghwtde_ultrawide.asi`, `ghwtde_ultrawide.ini` | [GHWT:DE Ultrawide Fix](https://github.com/jgoa156/ghwtde-ultrawide-fix): 16:9 vertical FOV for the 3D view, HUD and menus as a centred 16:9 picture; nothing at 16:9 |
| Optional - ReShade (WoR shaders) | `d3d9.dll`, `ReShade.ini`, `GHWoRHudModPreset.ini`, `reshade-shaders\`, `ghwt_bgfx.addon32` | ReShade 6.8.0 + the WoR preset; the add-on keeps effects off the HUD |

## Building

Requirements: Python 3 with Pillow, OpenCV and NumPy; Node.js; a Guitar Hero SDK checkout (`sdk.js`,
`png2img.js`) with `x360img.py`; the DE installed; textures extracted from your own Warriors of Rock copy. Game
assets are not in this repository: set the locations in `tools/paths.py` or through the environment variables it
lists (`GAME`, `GAME_CONFIG`, `GH_TOOLS`, `WOR_EXTRACT`, `DE_EXTRACT`, `GH5_VIDEO`, `RESHADE`, `ASI_LOADER`).

```
python build.py              # build/WoR_HUD
python build.py --install    # copy into the game folder
python build.py --package    # dist/GH5-WoR_HUD_<version>.zip (refuses a dev build)
python build.py --dev        # + the test harness scripts (tests/capture_band.py needs them)
plugin\build.bat             # plugin/build/wor_hud_fixes.asi (plugin\build.bat dev: + the test harness)
python tests/run_offline.py  # offline checks (never launches the game)
```

Versions: the zip's is `VERSION` in `build.py`; the plugin's is `plugin/src/version.h` (the first line of
`wor_hud_fixes.log`); the Ultrawide Fix's is its own `src/version.h`. `docs/MODLOG.md` has what each changed.

The add-on is built separately with `addon\build.bat` (Visual Studio C++ x86 tools; ReShade and Dear ImGui
sources in `addon\deps`, see `addon/README.md`).

## Layout

- `build.py`: builds, installs and packages the mods; `main()` runs the stages in order (`stage_sources`,
  `stage_descs`, `stage_theme_row`, `stage_theme_pak`, `stage_other_paks`, `stage_qb`, `stage_install`).
- `qb/*.q`: QB scripts as source (the SDK's text form; `//` lines are notes), read by `build.py qb_source()`.
- `tools/wor_1g.py`: the HUD itself (every position, size, tint and shadow setting is at the top of its section).
- `tools/`: desc generator, texture / font converters, pak helpers, `paths.py`.
- `tools/mocks/`: side-by-side mocks of settings on a calibrated in-game base (`tools/mocks/mock.py`,
  `mock_base.py`), used to approve every layout change before a build; `tools/preview_hud.py` is the renderer.
- `tools/oneoff/`: measurement and diagnostic scripts; `tools/calib/`: generators of `tools/data/*.npz`. Neither is
  run by the build.
- `tools/build_hashes.py`: fingerprints the build output (refactors must keep it identical).
- `tests/`: offline suite, in-game smoke test, passive screenshot collector.
- `addon/`: the background-only shaders ReShade add-on and the GH5 grade shader.
- `plugin/`: the HUD fixes plugin (`wor_hud_fixes.asi`); `tools/gen_plugin_names.py` writes its generated header.
  `plugin/src/wor_hud_fixes.cpp` includes `plugin/src/parts/NN_<feature>.inl` in order inside one namespace (a
  unity build: one translation unit, so a part sees everything the parts before it define).
- `docs/`: `HANDOFF.md` (current state), `MODLOG.md` (full history), `PLUGIN_NOTES.md` (plugin reverse engineering).
