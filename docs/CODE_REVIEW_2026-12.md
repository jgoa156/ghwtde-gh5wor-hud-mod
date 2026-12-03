# Code review: GH5 / WoR HUD mod + GHWT:DE Ultrawide Fix (2026-12-02)

Asked for by the user on 2026-12-02: "a FULL code review on both the WOR hud mod and ultrawide fix so we can optimize
its code so it is easier for future reviewing, specially since this project will be integrated natively in WTDE repo
in the future".

**Scope (all read in full or audited by script):**
- HUD repo `E:\Dev\ghwt\ghwt-wor-hud` (branch `fix/vocal-fill-inside-note`, plugin 2.19b):
  - the plugin `plugin\src\wor_hud_fixes.cpp` (4,451 lines) and `plugin\src\names.h` (generated, 140 constants);
  - the build `build.py` (1,369 lines) and `tools\wor_*.py`, `desc_*.py`, `preview_hud.py`, `gen_plugin_names.py`;
  - `tests\`;
  - the add-on `addon\src\ghwt_bgfx.cpp`.
- Ultrawide repo `E:\Dev\ghwt\ghwtde-ultrawide-fix` (1.3 WIP): `src\ghwtde_ultrawide.cpp` (1,813 lines), `build.bat`,
  `package.py`.
- Python was also audited with an AST script: function sizes, names assigned twice, imports inside functions, functions
  nothing calls, production code importing mocks.

**Status (2026-12-03 ~04:20; user: "plan the whole thing and execute it, BUT MAKE SURE ... WE HAVE NO
REGRESSIONS"):** A, B (run in game since), B8, C and D done and committed locally (not pushed), every step proven
byte-identical (table). E and the parts of C / D that would change compiled code are left for the WTDE port.

| Item | State |
|---|---|
| H1 stale `kSites` (+ 0x4778b0) | done |
| H2 diagnostics hook | done |
| 2.2 dead plugin code | done: 4,451 -> 3,672 lines |
| 1.6 / U7 dev tooling | done: `build.py --dev`, `plugin\build.bat dev` (`WOR_DEV`), Ultrawide `build.bat dev` (`UW_DEV`, `src\dev_dump.inl`); `--package` refuses dev builds; `tests\capture_band.py` refuses a non-dev install |
| 1.5 / U2 versions | done: `plugin\src\version.h` (2.20), Ultrawide `src\version.h` (1.3, read by `package.py`) |
| U1 install in DllMain | **not applied, on purpose**: 0.51 users' plugin 1.82 still checks 0x5a05e0, so the Ultrawide Fix must keep hooking it late |
| U3 thunk address | done (`g_tan_thunk`) |
| U6 `build.bat` flags | done (the `deps\` folder itself is still on disk) |
| B1 `wor_vocals` double definitions | done (`build_hashes.py`: identical) |
| B2 mock imports | done (`font_render` owns `text()`) |
| 4.3 dead Python | done (23 functions, 9 imports); `wor_menu_music.py` -> `wor_audio.py` |
| 2.4 version-tag comments | partly (the removed code's comments only) |
| B8 tools reorg | done 2026-12-03: 35 mocks -> `tools\mocks\`, 8 one-offs -> `tools\oneoff\`, 3 generators -> `tools\calib\` (each moved script finds `tools\` through `_TOOLS`); `tools\checks\` stays; offline 25 / 25; a fresh `python build.py --dev` gives the QB and all 6 paks byte-identical to the installed 2.22 files (sha1 compared; `baseline_dev_prefold.json` is older than 2.20a / 2.21, so it differs there by design) |
| B9 `verify\` | moot: not tracked in git |
| C: plugin split | done 2026-12-03 as a unity build: `plugin\src\parts\01..22_*.inl` (HUD), `ghwtde-ultrawide-fix\src\parts\01..08_*.inl` (Ultrawide, U4 by file), included in the old order inside the same namespace. Proof: the parts reassemble the old files line for line; with `/Brepro` (set `CL=/Brepro` and `LINK=/Brepro`, then `build.bat` / `build.bat dev`) all four .asi are byte-identical to before (HUD a9366d3b / 7861c2dc, Ultrawide e158e6c4 / 7a61114b), no warnings |
| C: not done, on purpose | `common\` library, `Element` view (H6), `addresses.h` as its own TU (H7), `LOG_ONCE` (H5), the element dispatch table (H9), `map_ui` split into functions: each changes the compiled code, so none can be proven byte-identical; they need game runs on every layout. Do them with the WTDE port (phase E) |
| D: B3 `build.py` stages | done: `main()` runs `stage_sources` .. `stage_install` on a context `b`; bodies unchanged |
| D: B4 QB to `.q` | done for the five literal scripts (`qb\*.q`, `// ` notes, `build.py qb_source()`); `SP_HIGHWAY_SCRIPTS` (generated), `wor_karaoke.scripts()` and `wor_battle.scripts()` (parameterised) stay in Python |
| D: B5 `wor_vocals` package | **not done, on purpose**: the mocks set `wor_vocals` module globals before rendering; a package re-exporting them would silently stop those patches reaching the code. Do it with the mocks moved to explicit parameters |
| D: B6 imports | done for stdlib / third-party (146 moved up); sibling-module imports stay lazy (import cycles: `wor_battle` / `wor_mp` / `hw_geom`) |
| D: B7 `gen_plugin_names` | done as helpers `h()` / `hs()` / `rgba()`, `names.h` byte-identical |
| D proof | release build vs `baseline_release_222.json` and dev vs `baseline_dev_222.json` (both in `tests\results\review-2026-12\`): identical except `texture_sources.json` (temp-folder names); release QB without test scripts; offline 25 / 25 |
| E | open (changes the desc-to-plugin contract; needs runs on every layout; with the WTDE port) |
| `ghwtde-ultrawide-fix\deps\` | still on disk and in git: deleting it was blocked by a safety check (`git rm -r deps` in that repo, by hand) |

The text below is the review as written on 2026-12-02 (line numbers are from before the changes).

Priorities:
- **P0**: a real risk (the mod can silently stop working, or a release can ship wrong).
- **P1**: large gain for reviewers and for the WTDE port.
- **P2**: cleanup.

---

## 0. Verdict and the ten things to do first

Both mods work and are carefully written:
- every patched address is byte-checked before use, and the plugin goes inert instead of crashing;
- the Ultrawide Fix's rules are data tables;
- `paths.py` holds every machine path;
- `tools\build_hashes.py` already exists to prove a refactor leaves the build output byte-identical.

What makes them hard to review is mostly accumulated history:
- One 4,451-line C++ file and one 2,684-line Python file.
- Experiments that are switched off but still in the source.
- Constants defined two or three times, where only the last one counts.
- Version history written into the code comments.
- A desc-to-plugin protocol based on "magic" z / size values.

| # | Pri | What | Where |
|---|---|---|---|
| 1 | P0 | Drop the two stale site checks that can make the whole HUD plugin go inert because of the Ultrawide Fix | `wor_hud_fixes.cpp:149-150` |
| 2 | P0 | One version source per mod; `package.py` would ship 1.3 code in a zip named 1.2 | `ghwtde-ultrawide-fix\package.py:6`, READMEs |
| 3 | P0 | Each `wor_vocals.py` constant defined once (37 are assigned 2-3 times; the first value is dead) | `tools\wor_vocals.py` |
| 4 | P0 | Production build code must not import mock scripts (it would break when mocks are archived) | `wor_vocals.py:515,560`, `wor_versus.py:195` |
| 5 | P1 | Delete dead code: plugin experiments (~330 lines), no-op features, diagnostics hook, dead Python functions | sections 2.2, 4.3 |
| 6 | P1 | Split the plugin into modules + one shared patch / log library for both plugins | section 6 |
| 7 | P1 | Split `build.py main()` (426 lines) into stages; QB scripts out of Python strings into `.q` files | `build.py:147-575` |
| 8 | P1 | Decide who owns ultrawide: today the HUD plugin also patches the canvas width (uw_*) | section 1.2 |
| 9 | P1 | Replace the magic z / dims / scale matching with explicit element ids (needed for WTDE) | section 1.4 |
| 10 | P2 | Move history out of code comments (226 version-tag lines) and the mocks out of `tools\` | sections 2.4, 5 |

---

## 1. Cross-cutting (both mods; the WTDE view)

### 1.1 P0: hidden coupling through `kSites`

- **The problem:** `kSites` in the HUD plugin (`wor_hud_fixes.cpp:113-158`) still byte-checks:
  - the transform update's prologue (`kTransformUpdate` 0x5a05e0, line 149);
  - its scale store (0x5a06b6, line 150).
- **Why they're stale:** the only code that patched them is the 1.16 experiment behind `WOR_LEAF_UNSTRETCH`, which is
  never defined (line 4415).
- **The conflict:** the Ultrawide Fix *does* hook 0x5a05e0 (`ghwtde_ultrawide.cpp:630`). It installs that hook late, at
  Direct3DCreate9, precisely to dodge this check; its comment at lines 1706-1709 says so.
- **What breaks it:** the plugin currently works only because of load order and timing. If either changes, the HUD
  plugin logs "inert: element transform update prologue ..." and **every HUD fix turns off**. Triggers include:
  - WTDE loading the plugin differently;
  - another ASI loader;
  - the Ultrawide Fix hooking in DllMain;
  - a deferred init.
- **Fix:**
  - Remove both entries.
  - Also remove the 0x4778b0 entry (line 137), which only exists for the diagnostics hook (2.1, H2).
  - Then the Ultrawide Fix may install its game hooks wherever it likes, and its comment can go.

### 1.2 P1: ultrawide lives in two places

The HUD plugin carries its own ultrawide code:
- `uw_kill_patch` (1934);
- `uw_spawn_try` (1965), which repoints the vocal highway's five readers of the canvas width W;
- `uw_widen` (2059);
- `uw_glow_widen` (3398).

Both plugins compute the same canvas extension (213.33 units per side at 2560x1080) independently.

For WTDE there should be one owner. Two options:
- **(a)** The Ultrawide Fix owns the canvas. It exports `extension()` and a "stretch this element" hook, and the HUD
  plugin only says *which* elements stretch.
- **(b)** In WTDE both become one engine-side feature: the 2D canvas width.

Either way, the HUD plugin's vocal-highway W repoints are canvas logic, not HUD logic.

### 1.3 P1: duplicated infrastructure

| Concern | HUD plugin | Ultrawide Fix | Add-on |
|---|---|---|---|
| Code patching | `install_jmp` (3893), `install_call` (3914), `write32` (396), `install_set_lights` (372), `uw_kill_patch` (1934), a repoint lambda | `install_jmp` (578), naked thunks, `hook_slot` (1660), `hook_import` (1740) | (ReShade API) |
| Logging | `log` (169, fflush per line) + ad-hoc static counters | `log_msg` (54) | ReShade log |
| QB checksum / hashing | `qbkey`-style via names.h, `find_symbol` (1126) | `qbkey` (172), `fnv1a` (202) | `fnv1a` (50) |
| "Where does the UI start in the frame" | n/a | composite pixel shader + back buffer RT (`before_draw` 1513) | first HUD draw (`inject_effects` 254, `is_back_buffer` 244) |

**Proposal:**
- One header-only library, `common\ghwt_patch.h`, used by both plugins:
  - a site table with expected bytes;
  - jmp / call / write helpers;
  - vtable and IAT hooks;
  - logging with `LOG_ONCE` / `LOG_N`.
- One "UI phase" detector shared by the Ultrawide Fix and the add-on.
- In WTDE these become the engine's own hook / log facilities.

### 1.4 P1: the implicit desc-to-plugin protocol

The plugin finds "its" elements by values the Python build happens to give them. `names.h` carries 140 generated
constants, for example:
- `kVNixieZ` 0.2;
- `kMpFillZ` 3.0515 / `kMpSrcZ` 3.0525;
- `kStreakNumZ` 13.2013;
- `kVsStreakZ` 8.0011 / 8.0012;
- the badge at z 0.05 and 256x256;
- needle anchor scales.

`gen_plugin_names.py` keeps both sides in sync, so it works. But:
- **It's fragile:** retune a z in a desc and a plugin feature stops silently, with no error.
- **It's opaque:** a reviewer can't see why z 3.0525 matters.

**For WTDE:** match by element id (`local_id` / id checksum, already readable at `kElementId` 0x2c) or by an explicit
desc property. Until then, `names.h` should state for each constant which feature depends on it.

### 1.5 P0 / P1: versions

| Item | Says |
|---|---|
| Ultrawide code (log lines 1801 / 1806) | 1.3 |
| Ultrawide `package.py:6` `VERSION` | **1.2** (a 1.3 build would be zipped as `GHWTDE-Ultrawide-Fix_1.2.zip`) |
| Ultrawide `README.md` / `README.txt` | 1.2 |
| HUD `README.md` table, `build.py:27` comment | "Ultrawide Fix 1.2" |
| HUD `build.py:24` `VERSION` (the zip) | 0.51 |
| HUD plugin log line | 2.19b |
| HUD `README.md` line 3 | "A data-only HUD theme" (there is a plugin since 1.x) |

**Fix:**
- One `version.h` per plugin; the packagers read it.
- One `VERSION` file for the HUD package.
- Document the plugin version vs package version relationship once in the README.

### 1.6 P1: developer and test tooling inside release builds

All of it is off by default, but it ships and every reviewer has to read it:
- **The HUD's test harness:**
  - The QB scripts `TEST_AUTOLAUNCH_SCRIPT` and `WoR_HUD_test_*` (`build.py:738-900`, ~160 lines of QB in Python
    strings) and the plugin's script wrapper (1047-1050). Gated by `[WoR_HUD] TestAutoLaunch=1`.
  - The 2.16 test-only venue fix.
- **The Ultrawide Fix:** the catalog, `DumpFrames`, frame dumps (`g_catalog_on`, `g_dump_frames`, 1036-1160).
- **The add-on:** frame dump and scrub (gated by `Debug=1`).
- **The HUD plugin's diagnostics:** `cond_float_hook` (2.1 H2) and the `WOR_DIAG_*` blocks (2.2).

**Proposal:**
- A `--dev` build flag (`build.py`) and a `/DDEV` compile flag (plugins).
- Release builds compile none of it.
- The harness passes the flags.

---

## 2. HUD plugin `plugin\src\wor_hud_fixes.cpp`

### 2.1 Risk (P0)

- **H1:** the stale `kSites` entries (section 1.1).
- **H2:** `cond_float_hook` (3118, installed at 4402: "observer update hooked (diagnostics)").
  - It's a 1.96 diagnostics hook, seen working in 1.97.
  - It costs a code patch, a site check (line 137) and a call per streak widget update, for at most 40 log lines.
  - Remove the hook, its site and `kCondFloatUpdate`.
- **H3:** `DllMain` → `init()` (4442) does all file I/O, VirtualProtect and symbol-table reads under the loader lock.
  - It's common for ASIs and works today.
  - In WTDE it becomes an explicit init call after the engine is up. Keep `init()` free of loader assumptions so that
    move is trivial.

### 2.2 Dead or no-op code (P1, ~600 lines)

| What | Where | Why it's dead |
|---|---|---|
| Ultrawide experiments: `probe_where`, `probe_arm_threads`, `probe_thread`, `transform_update_hook`, `canvas_thread`, `d3d_hook_thread` | 4060-~4390 | Only referenced inside `#ifdef WOR_ULTRAWIDE_PROBE / WOR_CANVAS_STRUCT / WOR_D3D_UP_REMAP / WOR_LEAF_UNSTRETCH` (4415-4437), never defined; superseded by the Ultrawide Fix; results already in MODLOG |
| `battle_card()` | 1327 (58 lines) | "kept for reference, no longer called" |
| The feather / dome machinery (`place_feathers`, `cut_drop` and their constants) | 672-674, 745, 958 | `kCutRot`, `kSoftCols`, `kSoftEdge`, `kCapDX`, `kCapChargeK` are all 0 ("1.76: off again", "1.78: off") |
| `note_drawn()` | 1861 | A pass-through alias of `note_root` |
| `WOR_DIAG_FILLS` / `WOR_DIAG_FIELDS` | 17 blocks, 2144-3564 | Interleaved through the vocal fill hot path; a diagnostics build that was last used for 2.0x. Move to a `diag_vocals.cpp` behind `DEV`, or delete |
| The 1.95 dumps, relay / jump / drift logs, battle tracking log | throughout | Permanent diagnostics in release; keep only the lines a user's bug report needs (version, each hook's install result, inert reasons) |

### 2.3 Structure (P1)

- **H4:** one translation unit, one anonymous namespace, 4,451 lines. The header comment documents Fixes 1-5 of the
  ~30 features now in it. Proposed split in section 6.
- **H5 (logging):** 116 `log(...)` calls.
  - Many use an ad-hoc `static int n = 0; if (n < 8) { ++n; log(...); }`. Use a `LOG_N(8, ...)` / `LOG_ONCE(...)`
    macro.
  - `log()` calls `fflush` on every line (178). Fine for crash forensics, but with the diagnostics gone it should
    flush only on startup lines and errors.
- **H6 (element access):** `*reinterpret_cast<void **>(field(e, kElementParent))` appears 31 times, plus first-child /
  next-sibling / z / dims reads by raw offset.
  - Add a small `Element` view with typed accessors: `parent()`, `first_child()`, `next()`, `id()`, `z()`,
    `dims()`, `scale()`, `texture()`.
  - This is also exactly the list of engine fields the WTDE port needs.
- **H7 (addresses):** 36 hex code / data addresses sit inline outside the constants block, e.g. `0x47659f`,
  `0x4aad3c`, `0x6403c8` in `kSites`, and `0xd5ab60` (1909, 1967) / `0x46e565` / `0x46cec6` (2009) in function bodies.
  - Move them into one `addresses.h`: name, address, expected bytes, what it is.
  - That table is the **porting map** for WTDE: every row becomes "the engine function / field this replaces".
- **H8 (`#define g_sp (*g_spp)`, 564):** a macro alias over a global pointer. Replace it with
  `inline StarPower &sp()`.
- **H9 (per-frame cost):**
  - `element_update_hook` (3456, ~420 lines) runs for every element every frame as a long texture-id if/else chain.
    A dispatch table (texture checksum → handler) makes it O(1) and reviewable per feature.
  - `vocal_edge_fade` (3231) walks up to 6 parents for every element while the vocal window is live. Cache the
    answer per element (mark it once when it's created).
- **H10 (ultrawide):** the `uw_*` code is in the HUD plugin (section 1.2).
- **H11 (magic-value matching):** section 1.4.

### 2.4 Comments (P2)

- 226 comment lines carry version tags, e.g. "1.78: off", "2.12 (mock_vocal_wor_v3 item 4)", "2.19a (runs 225926 /
  230108 ...)".
- Many are a full changelog of one constant.
- **Keep:** what the code does and why (the reverse-engineering facts: offsets, calling conventions, what the engine
  does).
- **Move:** when it changed and which run proved it, to `docs\MODLOG.md` / `docs\PLUGIN_NOTES.md`.
- This alone removes ~20 % of the file's text.

---

## 3. Ultrawide Fix `src\ghwtde_ultrawide.cpp`

The cleaner of the two:
- a real header;
- data-driven rule tables (`kDefaultIds`, `kDefaultTex`, `kNamedFrames`);
- settings in an INI with defaults in code;
- mutex-guarded shared maps;
- the D3D9 hooks are small and clear (1453-1770).

| # | Pri | Finding | Where |
|---|---|---|---|
| U1 | P0 | Game hooks are installed at Direct3DCreate9 only to dodge the HUD plugin's stale site check (1.1). After H1, install them in DllMain next to the FOV hooks: one init point, and drop the comment | 1704-1716 |
| U2 | P0 | `package.py` `VERSION = '1.2'` while the code is 1.3 (1.5) | `package.py:6` |
| U3 | P1 | The three naked thunks hardcode `mov eax, 7BE1C4h` instead of using `kTanThunk`. Reference one variable from the asm (`mov eax, g_tan_thunk`) so the address lives in one place | 653, 710, 727, 750 |
| U4 | P1 | `map_ui` is 207 lines. Split it per mode (stretch / cover / slice / tile / wide / anchor) with a small dispatch | 1057-1263 |
| U5 | P1 | `install_jmp` duplicates the HUD plugin's: shared library (1.3) | 578 |
| U6 | P1 | `build.bat` passes `/I deps\reshade\include /I deps\imgui`; the source includes neither (1.0 ReShade add-on leftovers). Drop the flags and `deps\` | `build.bat:13-14` |
| U7 | P2 | Developer tooling (catalog, dump, `DumpFrames`) is compiled into release; off by default. Move it behind `DEV` (1.6) | 1036-1160, 1445-1450 |
| U8 | P2 | `HorPlusSites` bits 3-4 crash at boot (1.2 notes). Keep the bit layout, but say "unsupported" in the INI comment, or remove those two sites | 661-680 |
| U9 | P2 | The 1.0 add-on migration check in DllMain (`ghwtde_ultrawide.addon32`): keep for 1.x, drop in 2.0 / WTDE | 1794-1804 |
| U10 | P2 | `g_ps_hash` is never pruned (no destroy hook): it grows with every pixel shader ever created. Harmless in practice (the game creates a fixed set); note it, or hook Release | 1484, 1624-1633 |
| U11 | P2 | `g_game_mutex` is locked per element in `transform_hook` and per draw in `begin_draw`. Fine at this load; in WTDE the handoff becomes direct engine data | 421-516, 1111, 1309 |
| U12 | P2 | Mock JPGs in the repo root (git-ignored, ~1.6 MB of clutter) | root |

---

## 4. Build pipeline (Python)

### 4.1 P0

- **B1:** `tools\wor_vocals.py` assigns 37 module constants two or three times. Python keeps the last, so the earlier
  definitions are dead and **misleading**: a reviewer who edits the first one changes nothing. Examples (line numbers
  of each assignment):
  - `FILL_GLOW_GAIN` 1804 / 1810 / 1818;
  - `SP_GLOW_RGB`, `SP_GLOW_GAIN` 301 / 1945;
  - `NOW_BOX` 274 / 1898;
  - `PHRASE_MARK_RGBA` 1910 / 1983;
  - `FRAME_BLUE` 56 / 1974;
  - `WORD_H` 114 / 1976;
  - `LYRIC_BAND_Y/H/A` 177 / 1965;
  - the whole `SPK_*` group 1857-1865 / 1913-1919;
  - `COMET_SPARK` 188 / 190 / 196.

  Fix: one assignment each, at the top of its section, with its final value. The tests (`build_hashes.py`) prove the
  output didn't change. `wor_1g.py` has one more (`RAIL_Z` 112 / 118).
- **B2:** production code imports a mock script:
  - `wor_vocals.py:515` and `:560`, and `wor_versus.py:195`, do `import mock_fail_popup as fonts` (text rendering
    helpers);
  - `wor_vocal_cal_v3.py` (the generator of `tools\data\vocal_wor_v3.npz`) imports `mock_vocal_wor_v3` / `_v2`.

  Moving the mocks would break the build. Fix: move the font helpers into `wor_font.py` (or `text_render.py`), and
  move the calibration generators and the mock code they need into `tools\calib\`.

### 4.2 P1: structure

- **B3:** `build.py main()` is 426 lines (147-575): DE sources, descs, layouts, textures, QB, paks, install, package.
  Split it into stage functions on a small `Build` context (`sources()`, `descs()`, `layouts()`, `theme_pak()`,
  `qb()`, `ui_pak()`, `gem_paks()`, `install()`, `package()`). Same output, checked by `build_hashes.py`.
- **B4:** QB scripts live in Python string literals with escaped QB text:
  - in `build.py`: `SP_HIGHWAY_SCRIPTS` 601, `CAREER_METER_SCRIPT` 714, `TEST_*` 738-900, `PRACTICE_GUARD_SCRIPT` 959,
    `STAR_SPARKS_SCRIPT` 1012, `SIXTH_STAR_SCRIPT` 1024;
  - `wor_karaoke.scripts()` (377 lines) and `wor_battle.scripts()` (198 lines).

  Move them to `qb\*.q` source files with named placeholders filled by the build. This is the biggest readability win
  for the QB side, and it's the form WTDE would carry them in.
- **B5:** `tools\wor_vocals.py` is 2,684 lines (notes, outline, fill, glows, lyrics, comet / star, spikes, layout).
  Split it into a `vocals\` package: `layout.py`, `tex_notes.py`, `tex_glow.py`, `lyrics.py`, `star.py`, with the
  constants per module.
- **B6:** imports inside functions: `wor_vocals` 83, `wor_art` 31, `wor_battle` 21, `wor_1g` 19, `wor_band` 17,
  `wor_versus` 16.
  - Most are `numpy` / `PIL` / sibling modules imported lazily.
  - Hoist them to the module top. They're always needed by the build, and lazy imports hide the dependency graph.
- **B7:** `gen_plugin_names.main()` is 227 lines of f-strings writing 140 constants. Make it a table (C name, type,
  Python expression, comment) so each constant is one row and the generator is ~40 lines.

### 4.3 Dead code (P1)

- **`build.py`:**
  - `needle_script` (1097);
  - `menu_music` (1222), which is never called. `tools\wor_menu_music.py` duplicates the separate
    `ghwtde-all-main-menu-music` repo, so drop both from this repo.
- **`desc_edit.py`:** `get_elem` (89).
- **`pak_list.py`:** `tex_dict` (42).
- **`wor_art.py`:** `electrify` 85, `tube_glow` 128, `edge_strip` 332, `wedge_strip` 344, `shrink_into` 426,
  `neon_bottom` 464, `glow_tint` 560.
- **`wor_versus.py`:** `sp_tube_box` 143.
- **`wor_vocals.py`:** `pp_rgb` 618, `_sp_glow_211` 826, `_note_211` 1017, `swell_fw` 1161, `fill_mid` 2153,
  `_spk_fill_211` 2421.

(`tests\run_offline.py`'s functions are found by name prefix, so they're not dead.)

### 4.4 P2

- **B8:** `tools\` holds 31 `mock_*.py` (355 KB) and one-off measurement scripts next to the build modules:
  `check_vocal_cal_208`, `measure_209`, `line_measure`, `wedge_check`, `dump_mem`, `dump_info`, `star_spin`,
  `shader_mock`. Move them:
  - mocks → `tools\mocks\`;
  - one-offs → `tools\oneoff\`;
  - generators of `tools\data\*.npz` (`note_outline_216/218.py`, `wor_vocal_cal_v3.py`) → `tools\calib\`.

  Then `tools\` is only what the build runs.
- **B9:** `verify\` (dozens of comparison PNG / DDS from 0.2x) → `docs\mocks\archive\` or out of git.

---

## 5. Tests, add-on, docs

- **Tests:**
  - `tests\run_offline.py` (25 checks) and `tests\capture_band.py` are solid. The harness's save / INI backup and
    restore is the safety net the user relies on: keep it as is.
  - `tests\golden_textures.json` was last updated 2026-10-03; regenerate it after the cleanup.
- **Add-on `addon\src\ghwt_bgfx.cpp`:**
  - The header still says "Phase 1 (this build) is the investigation tooling". It is the shipping background-only
    shader add-on, with that tooling off by default. Rewrite the header.
  - Its "first HUD draw" detection and FNV-1a shader identity duplicate the Ultrawide Fix's (1.3).
- **Docs:**
  - `docs\HANDOFF.md` is 320 KB and mostly history. Keep only the current state (sections 0-7) and move the history
    sections to `docs\MODLOG.md`.
  - `README.md` line 3 ("data-only") and the Ultrawide 1.2 row are stale.
  - `docs\RELEASE_NOTES.md` line 44 (the x1 bulb) is stale (already listed in HANDOFF 0.4).

---

## 6. Target layout (for review now, and for the WTDE port)

```
common\ghwt_patch.h          site table + byte checks, jmp / call / write, vtable / IAT hooks, LOG / LOG_ONCE / LOG_N
common\ghwt_engine.h         Element view (parent, children, id, z, dims, scale, texture), find_symbol, qbkey
plugin\src\
  main.cpp                   init order, inert handling, version
  addresses.h                every engine address + expected bytes (the WTDE porting map)
  star_power.cpp             lights, multiplier badge, SP tube, needle, star burst particles
  vocals.cpp                 phrase tracker, highway clock, fill, swell, comet / star, edge fade
  multiplayer.cpp            band / versus / battle meters, streak widgets
  text_fonts.cpp             score separators, font load / unload, menus
  element_dispatch.cpp       the per-element update hook as a texture -> handler table
  ultrawide_bridge.cpp       (until the canvas has one owner) the uw_* code
  names.h                    generated; each constant says which feature depends on it
ghwtde-ultrawide-fix\src\
  main.cpp / fov.cpp / ui_map.cpp (map_ui split per mode) / d3d9_hooks.cpp / settings.cpp / dev_catalog.cpp (DEV only)
build\  (Python)
  build.py (stages only) · qb\*.q · tools\vocals\ · tools\calib\ · tools\mocks\ · tools\oneoff\
```

**WTDE mapping:** every `addresses.h` row and every hook becomes one of:
- an engine-side change in WTDE's C++ (the hooked function gets the behaviour directly);
- a QB / desc change (most of the HUD is already data);
- a setting.

The per-feature split above is designed so each file maps to one WTDE pull request.

---

## 7. Plan, in safe order (A and B applied 2026-12-03, see Status at the top)

| Phase | Contents | How it's proven safe | Needs a game run? |
|---|---|---|---|
| A | P0 fixes: H1 (+ the 0x4778b0 site), H2, U1, U2, B1, B2 | Python: `build_hashes.py` identical + offline tests 25 / 25. Plugins: compile clean; the log shows the same hooks installed | Yes, one 30 s run per mod (H1 / U1 change init) |
| B | Dead code out (2.2, 4.3), dev / test tooling behind `--dev` / `DEV` (1.6), comments slimmed (2.4), mocks / one-offs moved (B8, B9) | Same as A; `build_hashes.py` must stay identical (the test-harness QB moves to `--dev`, so the release QB changes and the harness passes `--dev`) | One run (harness with `--dev`) |
| C | Plugin split into modules + shared `common\` library (section 6), `Element` view (H6), `addresses.h` (H7), `LOG_*` (H5), element dispatch table (H9), `map_ui` split (U4), thunk address (U3), `build.bat` flags (U6) | No behaviour change intended: same log lines, same frames as the last run (`capture_band`'s frame diff) | One run each, 3g1v + 1v |
| D | `build.py` stages (B3), QB to `.q` files (B4), `wor_vocals` package (B5), imports (B6), `gen_plugin_names` table (B7) | `build_hashes.py` identical: pure refactor | No |
| E (WTDE prep) | Explicit element ids instead of magic values (1.4), one ultrawide owner (1.2), one UI-phase detector (1.3), version files (1.5), docs trimmed (5) | Changes the desc-to-plugin contract: mock-free but needs runs on every layout | Yes, every layout |

**Recommendation:**
- Do A now: it removes real risk and is small.
- Then B and D, which are mechanical and fully provable offline except B's single harness run.
- Plan C and E with the WTDE integration in view, one feature at a time.
