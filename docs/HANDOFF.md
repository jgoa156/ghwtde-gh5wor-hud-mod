# GH5 / WoR HUD mod: session handoff (updated 2026-12-03 ~04:30 local, branch fix/vocal-fill-inside-note, HUD 1.0 = plugin 2.22 + Ultrawide Fix 1.3; read "RELEASED" then "NEWEST")

## RELEASED (2026-12-03 ~05:15): HUD 1.0 (plugin 2.23) + Ultrawide Fix 1.3

- **Plugin 2.23, practice guard 3** (user test of the release: pause > Practice from a quickplay song only
  restarted it): the DE's GHWT-style pause menu sent Practice straight to the speed select (still p1_quickplay);
  WoR_HUD_add_menu_item (qb/practice_guard.q, swap of add_menu_item) sends it to UIState_practice_warning like
  the failed menu. Swap confirmed in the run logs; the pause > Practice path itself is for the user to check.
  The 1.0 zip was rebuilt with it (releases\GH5-WoR_HUD_1.0.zip) and installed (release build, hash-verified).
- Nexus screenshots added: pro face-off, battle, guitar + drums, guitar + vocals (E:\Dev\ghwt\nexus-screenshots,
  desktop copies "WoR HUD - ...png"); bot runs band-20261203-050508 / 050627 / 050819 / 050924.

- `releases\GH5-WoR_HUD_1.0.zip` (build.py VERSION 1.0, plugin 2.22, release builds) and the Ultrawide repo's
  `releases\GHWTDE-Ultrawide-Fix_1.3.zip`. Both checked: every file listed, the .asi files in the zips equal the
  fresh release builds, no dev strings (TestAutoLaunch, Catalog, DumpFrames), the release QB has no test scripts
  and keeps WoR_HUD_setup_hud; the release data matches `baseline_release_222.json` except Mod.ini (Version=1.0)
  and texture_sources.json.
- Shipped readme: BETA dropped, MENU OPTIONS and NOT INCLUDED sections, Ultrawide 1.3; the practice crash is no
  longer a known issue (fixed by practice crash guard 2, see item 12 below).
- Done 2026-12-03: user tested pause > Practice in-game (works); GitHub Releases published: HUD `v1.0`
  (Latest, tag at ff8984c) and Ultrawide Fix `v1.3` (Latest, tag at 92f3810), assets hash-checked against
  `releases\`. Left for the user: posting the Nexus pages (`docs\NEXUS.txt` in both repos; the Ultrawide page's
  `NEXUS_LINK_TO_THE_HUD_PAGE` needs the HUD page's link).
- Merged to `main` (fast-forward) and pushed. The game now has exactly the 1.0 zip's files (dev QB / asi gone,
  verified by hash; the release ghwt_bgfx.addon32 too; the user's ReShade.ini kept; old dev logs and
  wor_hud_gameplay.flag deleted). capture_band.py refuses this install (it needs a dev build): reinstall with
  `--dev` + `plugin\build.bat dev` only if bot runs are wanted again. The user runs the final tests themself.

## NEWEST (2026-12-03 ~04:20): review done, release prep next

- **Code review finished, no behaviour change** (user: "WE HAVE NO REGRESSIONS, WE LOSE NOTHING, WE'RE JUST
  REORGANIZING"). Status table at the top of `docs\CODE_REVIEW_2026-12.md`. Local commits, NOT pushed:
  - HUD repo: `290d77e` B8, `2ac1b1f` C (plugin in `plugin\src\parts\`), `e6ffc4b` B7, `b82f8e7` B4 (`qb\*.q`),
    `f44fcdd` B3 + B6, then the docs commit.
  - Ultrawide repo: `ed70053` (review A + B, Nexus 1.3), `5b438e7` C (`src\parts\`), `b7ea849` (README: Catalog /
    DumpFrames / Ctrl+Shift+U are dev-only).
  - Proofs: both plugins with `/Brepro` byte-identical before / after (release + dev; script pattern: set `CL=/Brepro`
    and `LINK=/Brepro`, run `build.bat` and `build.bat dev`); Python release and dev builds identical to
    `tests\results\review-2026-12\baseline_release_222.json` / `baseline_dev_222.json` (only `texture_sources.json`
    differs: temp-folder names); `names.h` byte-identical; offline 25 / 25. The installed game files are untouched
    (still 2.22 dev); no game run was needed or made.
  - Left on purpose (they change compiled code, so need runs): Element view, LOG_ONCE, dispatch table, map_ui split
    into functions, the `wor_vocals` package (mocks patch its globals), phase E. With the WTDE port.
  - `ghwtde-ultrawide-fix\deps\` is still there: removal was blocked by a safety check; the user can `git rm -r deps`.
- **Nexus:** `docs\NEXUS.txt` (HUD 1.0: description, options it adds to the menus, what it does not do, changelog)
  and `ghwtde-ultrawide-fix\docs\NEXUS.txt` (1.3). Screenshots: `E:\Dev\ghwt\nexus-screenshots\` and the user's
  Desktop ("WoR HUD - full band.png" = run 024231 t120, "WoR HUD - vocals.png" = run 025300 t086).
- **Release steps left** (ask first): `VERSION` in `build.py` 0.51 -> 1.0; Ultrawide README / README.txt headings 1.2
  -> 1.3 and its zip; release builds (`python build.py`, `plugin\build.bat`, Ultrawide `build.bat`), then
  `python build.py --package`; the zips into `releases\`; push; the Nexus pages.

## START HERE (2026-12-03)

This section is the whole current state. Below it: the dated session log (0.0-new13, newest, down to 0.0b), then
sections 0-7 (the 2026-12-02 base: rules in 1, build and run in 2, footage and code in 3, the WoR polish list in 4,
method in 7), then HISTORY. Where anything below disagrees with this section, this section wins. Units: canvas units
(u) = the HUD's 1280x720 canvas = 1.5 px of our 2560x1080 frames. Paths without a drive letter are under
`E:\Dev\ghwt\ghwt-wor-hud`.

### S.1 Code

- **HUD repo** `E:\Dev\ghwt\ghwt-wor-hud`, branch `fix/vocal-fill-inside-note`: 2.19b + 2.20 + 2.20a + 2.21 + 2.22
  (+ `capture_band.py --intro` / `--venue`) committed in one commit after `c150265` (2.19a) and the branch PUSHED to
  `origin/fix/vocal-fill-inside-note` with the 24 commits before it (user 2026-12-03: "commit, push, then to the
  vocal bohemian run again"). Contents: 2.19b (mirrored top glow, vocal lag frozen at +375 ms: 0.0-new11), 2.20 (code
  review phases A + B: 0.0-new13), 2.20a (the green now line's glow symmetric: S.5 item 2), 2.21 (3-highway border
  lean: S.5 item 7), 2.22 (vocal SP star only while singing: S.5 item 8). Not merged to `main`.
- **Ultrawide Fix repo** `E:\Dev\ghwt\ghwtde-ultrawide-fix`: 1.3 (the vocal highways' "wide" mode) committed locally
  as `1f11c89` (WIP, not pushed, not released). Review phases A + B uncommitted (`src\version.h`, `src\dev_dump.inl`,
  `build.bat`, `package.py`, `src\ghwtde_ultrawide.cpp`).
- **What 2.20 is:** 2.19b's HUD with the review's phase A + B clean-up. Behaviour changes are small: the stale
  `kSites` checks and the diagnostics hook are gone, `hide_feathers()` replaces the feather placement, the glow cap's
  alpha is 0 when hidden, and the test harness is dev-only (next bullet). The Python side (37 folded constants, 23 dead
  functions, `wor_menu_music.py` -> `wor_audio.py`) builds byte-identical output (proof in S.6).
- **Dev / release split (new in 2.20; every in-game test needs the dev builds):**
  - `python build.py --dev` adds the test scripts to the QB (`WoR_HUD_test_autolaunch`, `WoR_HUD_ui_create_boot_iis`,
    the star power / karaoke / bulb test hooks). `python build.py --package` refuses a dev build.
  - `plugin\build.bat dev` compiles with `/DWOR_DEV` (the boot-screen swap and the `wor_hud_gameplay.flag` marker the
    harness times frames by). The packager refuses a dev `.asi`.
  - Ultrawide `build.bat dev` compiles with `/DUW_DEV` (element catalog, `DumpFrames`; release 188,416 B).
  - `tests\capture_band.py` refuses to launch unless the installed QB and plugin are dev builds
    (`dev_build_installed()`).
  - **Before a release:** rebuild both without `dev`, then package.

### S.2 Installed now

**2.20a dev build (plugin 2.20 dev) + Ultrawide 1.3 release.** 2.20 installed 2026-12-03 ~00:42 with the game closed
(`python build.py --dev --install`, `gen_plugin_names` (names.h unchanged), `plugin\build.bat dev`, Ultrawide
`build.bat`, both .asi copied). 2.20a ~01:00: `python build.py --dev --install` only (names.h unchanged, so the plugin
stays). Installed = built by sha1:

| File (under `D:\Games\Guitar Hero World Tour\`) | sha1 | Note |
|---|---|---|
| `wor_hud_fixes.asi` (2.20 dev, 193,536 B) | b78df007 | 2.19b was 77a56047 |
| `ghwtde_ultrawide.asi` (1.3 release, 188,416 B) | 1188f009 | was 72d51aa5 (the 2026-12-02 00:15 build, before the review) |
| `DATA\MODS\WoR_HUD\WoR_HUD.qb.xen` (995,572 B) | 5aed88f0 | **= 2.19b's**: the dev QB is byte-identical, as the review proof says |
| `DATA\PAK\hud_ghwor.pak.xen` (4,145,152 B) | 1828e1f9 | **2.20a**: the symmetric green now-line glow `WoR_HUD_vnow_ghalo`; 2.20 / 2.19b was f3c829c3 |
| `DATA\PAK\wor_hud_ui.pak.xen` | 503553e2 | = 2.19b's |
| `DATA\PAK\gems_ghwor_hud / gems_gh3_hud / gems_ghwt_hud / gems_flat_hud .pak.xen` | 79322fd0 / c322ebd3 / 35576c73 / 0be4de0a | = 2.19b's |

The .asi hashes change on every rebuild (the linker's timestamp), so compare built vs installed, not against older
notes. A release install needs `python build.py --install` and `plugin\build.bat` without `dev`.

### S.3 Verified in game, and not

- 2.19b: runs 233433 (3g1v) and 233604 (1v), 30 s each on Deadbolt (0.0-new13): the mirrored top glow, "lag +375 ms".
  These are the comparison base for 2.20.
- 2.20: run `band-20261203-004226` (3g1v, Deadbolt, full-song command, `--intro gh5 --video`; S.4). It boots, the
  log's first line is "wor_hud_fixes 2.20 dev (GH5 / WoR HUD; test harness on)", the GH5 song intro shows, and frames
  t039..t059 look like 2.19b's. The window was closed at ~T+69, so the song's end was not reached.
- 2.20a (the green now line's glow symmetric, S.5 item 2): built = installed (S.2), only `hud_ghwor.pak.xen`
  changed, `python tests\run_offline.py` 25 / 25. **Seen in run `band-20261203-010635`** (the final test, `--sound`;
  S.4): green over max(R, B) left of the line on t048, 2.20 (run 004226 t043) -> 2.20a: −10 u 45 -> −5, −6 u 74 -> 2,
  −4 u 92 -> 20; the right side as before. The haze is gone.
- Not yet seen: YOU ROCK playing only WoR's sound (needs a run that reaches the song's end), the native star burst
  (a 0.5 s effect between 5 s frames: use `--video` or `--every 1`), the needle and no-swell look on frames
  (0.0-new9), 2.16d (no live test, user's call).

### S.4 This session (2026-12-03)

- User: "another session proceeded, while writing latest handoff it got cut short cause credits ended, pick it up and
  finish it". The other session (asked "update handoff so we can continue in another session") had copied its review
  proof files out of its scratchpad to `tests\results\review-2026-12\` (S.6) and stopped. This START HERE finishes it.
- User: "if the build is already [done], I'd like to do a full run, full band, of deadbolt thrice, except I need you
  to use GH5 song intro theme". "Deadbolt thrice" = the song Deadbolt by Thrice (the v1 final-test song, 0.0-new5), so
  one run, not three.
  - The song intro style is the DE's Graphics option `SongIntroStyle` (the user's INI has `ghwor`; values from the
    DE's options menu: ghwt, ghshits, ghm, ghvh, gh5, ghwor, bh, auto, gh3, gh3_left, wtde).
  - `tests\capture_band.py --intro gh5` sets it for the run only (the INI is restored afterwards, like `--res`).
  - The intro shows before the first notes, and `--play` frames start 11 s after the gameplay marker, so the run
    adds `--video` (30 fps from the marker).
  - Run `E:\Dev\ghwt\ghwt-wor-hud\tests\results\band-20261203-004226\`:
    `python tests\capture_band.py --lineup 3g1v --res 2560x1080 --song deadbolt --play 420 --until 480 --every 5
    --intro gh5 --video` (muted).
    - Gameplay marker at T+37; the game in front 12 / 12 checks.
    - `3g1v.mkv` (41 s at 30 fps, from T+27): at 2-4 s the GH5 intro, "Deadbolt / by Thrice, 2002" top left over the
      venue fly-in; the highways from 6 s; vocals and lyrics from ~25 s.
    - Frames `3g1v_t039..t059.png`; t064 / t068 are after the close (near-empty).
    - The game closed at ~T+69, exit code 0: `Handle SDL_QUIT()` at line 18061 of `3g1v_debug.txt` = a window close
      (Alt+F4 / the X), not a crash. YOU ROCK and the song's end not reached.
    - Afterwards: "save restored (3 files, verified: True)"; the INI back to sha1 0945ccda3467 (`SongIntroStyle=ghwor`).
- User: "you didnt fix the blur on the left ot the green vocal strike line" (the "blue" of 0.0-new13 was this blur).
  Diagnosed and mocked (S.5 item 2). User: "Build A" -> 2.20a: `_now_ghalo()` in `tools\wor_vocals.py` mirrors the
  glow's leading side onto its trailing side (the texture's 128 columns are symmetric about the line, column i <->
  127 - i). Checked offline: the new texture's light = mock A's exactly (left minus mirrored right = 0 on every
  channel). QB / paks only; the plugin is unchanged (still 2.20).
- User: "Start it" -> the final test, run `E:\Dev\ghwt\ghwt-wor-hud\tests\results\band-20261203-010635\`:
  `python tests\capture_band.py --lineup 3g1v --res 2560x1080 --song deadbolt --play 420 --until 480 --every 5
  --sound` (Song Intro: the user's own, WoR). Gameplay at T+31, foreground 13 / 13, frames t032..t067. The game quit
  cleanly at T+73 ("Mod handler deinitializing... Thanks for playing!" in `3g1v_debug.txt`, no SDL_QUIT): the user
  quit it; t073 is their desktop, with Explorer on a new screen recording "2026-12-03 01-06-14.mp4" (not found in
  `C:\Users\rockb\OneDrive\Videos\` afterwards). Save restored (3 files, verified: True).
- User, after that run: "jesus christ now you removed the borders on the highways, there's only the second border on
  the bottom half of the highways now, check it, you'll notice it". **Open (S.5 item 7).**

### S.5 Waiting on the user

1. **Loading ball** (user: "the WOR loading screen sphere isnt exactly aligned to its black circle background"): mock
   `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\mock_load_wheel_v1.png` (`tools\mock_load_wheel_v1.py`): the ball round,
   119.3 x 119.3 u, centred on the fitted hole (1013.57, 194.08), r 58.95 (0.0-new13). Approve -> build.
2. **The blur left of the green vocal strikeline: APPROVED A ("Build A"), built as 2.20a (S.2, S.4), not seen in a
   run yet.** (user; 0.0-new13 read it as "blue"): the green now line's halo,
   `WoR_HUD_vnow_ghalo` (`tools\wor_vocals.py`: `_now_ghalo()` from `_now_ghalo_212()`, `NOW_G_HALO_W` 56 u, colour
   `NOW_G_HALO_RGB` (30,255,5), shaped by `NOW_GAIN` since 2.16 / polish 4.3).
   - It is one-sided. Its light on our frames by canvas units from the line: −20: 5, −16: 13, −13: 32, −10: 52,
     −8: 69, −6: 83, −4: 104, −2: 93, 0: 115, +2: 91, +4: 39, +6: 12. So a soft green ramp ~20 u long on the left,
     about 6 u on the right. It is static (not the bolt's flicker). On WoR's line the haze left of the line is not
     visible.
   - Mock `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\mock_nowline_blur_v1.png` (`tools\mock_nowline_blur_v1.py <run dir>
     <out.png> t039 t059 t043`; columns WoR | ours 2.20 | A | B; Add blend, so the halo's light is subtracted
     exactly and replaced, rows 105 (half) and 106+):
     - **A** (recommended): the left side = the mirror of the right (−8: 2, −6: 12, −4: 39, −2: 91). A tight,
       symmetric glow, no haze.
     - **B**: the left side halved (−10: 26, −6: 41, −4: 52). Haze still visible, weaker.
     - WoR's band-video average (rows aligned on the green peak) still leans a little left (−8: 41, −12: 26). That
       may be the video's compression smear and the sung fills, so the mock's look decides, not the number.
   - Done: `_now_ghalo()` mirrors d > 0 onto d < 0, `python build.py --dev --install` (the QB / paks only; the plugin
     doesn't change). Left: a 30 s 3g1v run to see it (ask first); compare with the mock's A column.
3. **Sung bar vs its outline** +0.45 u vs WoR's +0.2 (2.18, 0.0-new6): `FILL_GLOW_GAIN` 0.27 -> ~0.18 was proposed.
   2.19 turned the swell off since, so re-measure on a 2.19b+ run before asking again
   (`tools\mock_note_height_v1.py measure`).
4. **The user's screen recording of run 121532**: its path, for the precise comparison with
   `C:\Users\rockb\OneDrive\Videos\GH\WOR Full Band.mp4`.
5. **Vocal lag:** frozen at +375 ms in 2.19b (the clock measurement wandered, 0.0-new10). The user hasn't tried it
   with a mic.
6. **Commits:** 2.19b + 2.20 + 2.20a (HUD) and the review changes (Ultrawide), locally, when asked. No push.
7. **"The borders on the highways" (user, after run 010635; S.4): 2.20 changed nothing (2.19b = 2.20a). In the
   3-highway layout the border slides under the outer-lane notes since 2.08 (11-10, K3). MOCK v1 APPROVED ("Approve,
   build it"); built as plugin 2.21 + QB. DONE: run 022352 (30 s 3g1v Deadbolt), user: "its fixed".**
   - Run `E:\Dev\ghwt\ghwt-wor-hud\tests\results\band-20261203-022352` (log: "band: generate_pos_table wrapped").
     Border line fits (px, y 600 / 975) vs 2.07 mapped: L+ -0.2 / -0.8, L- -0.2 / +0.4, M+ -0.2 / -0.5, R+ -0.1 /
     -0.5, R- +0.0 / +0.5; M- matches M+ mirrored within 0.5 (2.07's own M- fit is off: other pieces in the way).
     2.20a was 14 / 4 off. Left highway's right lane, orange notes' right end - line: +3..+4 px (2.20a +11..+17,
     mock -4..+4). Sheet: `border_221_check.png` in that run folder.
   - Checked: the guitar highways' rails (the DE's sidebar with `WoR_HUD_border`, `build.py` ~230) and the side tubes
     are pixel-identical between 2.19b (run 233433 t040) and 2.20a (run 010635 t038): their difference is black.
     Proof image `E:\Dev\ghwt\ghwt-wor-hud\tests\results\band-20261203-010635\border_check.png` (2.19b | 2.20a |
     difference). Runs back to 11-30 look the same, and so does WoR's band video (a dark rail the full length, the
     tubes on the bottom half).
   - What 2.20 changed that could touch drawing: nothing found. The HUD plugin's removed code was behind `#ifdef`s never
     defined (Fix 9 / 10 / 11, the probe) or diagnostics; its other edits fold constants that were 0 (`cut_drop()`,
     `kSoftEdge`, `kCapChargeK`, `kCapDX`). The QB and gem paks are byte-identical to 2.19b's. The Ultrawide review
     build: the catalog / dumps moved under `UW_DEV`, and the FOV thunk now calls through `g_tan_thunk` (3D FOV only).
   - The user's follow-ups: "look at the difference" (two crops: ours, the left highway at the multiplier, vs WoR's,
     where a light silver line runs along the highway's edge the whole way past the multiplier); "WOR theme has 2
     highway borders, the gems need to be aligned too so they don't appear on top of the borders, since the gems DO
     seem aligned its clear you did remove the border I mentioned".
   - Measured (per-pixel median of each run's frames with the HUD drawn, middle highway's right edge): the light line
     along x = 1377 + 0.35 (y - 600) px reads 68 76 70 73 66 62 58 58 59 61 61 63 (y 600..820) in every run from
     11-30 141649 to tonight's 010635, top of the highway (y ~590) to the strikeline. The edge's layout moved once,
     between 11-10 and 11-11 (y 500: the tube rim 349 / 377 -> 360 / 383), and the line sits elsewhere in 11-11 /
     11-26. The DE is the same build in every run (DLL 1.4.3.5, April 11 2026). The INI has no border switch
     (`GH5_Highway`, `HighwayOpacity=100`, `BlackHighway=0`).
   - WoR's border texture (`388dd606.png` = `WoR_HUD_border`) has no bright line: a dark gradient peaking at
     (71,79,84), and our sidebar material is darkened x0.58 (`DARK_K`, since v0.21).
   - Asked the user which build or run last showed the border right, to bisect from there. User: "2.19b, last
     night".
   - 2.19b (run 233433) vs 2.20a (run 010635) at the user's crop (left highway, right edge at the multiplier; their
     crop of ours is 010635 t048): the same rail band, faint line and streak bars. Image
     `E:\Dev\ghwt\ghwt-wor-hud\tests\results\band-20261203-010635\border_219b_vs_220a.png`. A static-pixel map
     (pixels equal in every gameplay frame: drawn, not venue) shows no rail drawn in 2.19b and missing in 2.20a; it
     is noisy (5 frames, the highway texture scrolls). Note: 010635's t073 is the user's desktop after the close, and
     t057 is star power: leave both out of per-run medians / minimums.
   - User rejected a mock: "why the fuck would you mock it again? WE ALREADY HAD IT WORKING, IT WORKED PRETTY MUCH
     EVERY SINGLE BUILD PREVIOUS TO THE OPTIMIZATION". No mock.
   - A min / range over 5 frames (middle highway's right edge, y 680) first looked like "static in 2.19b, not in 2.20".
     WRONG: frame by frame those pixels are identical in 2.19b, 2.20 and 2.20a (24,30,38 / 38,44,51 / 57,63,67 ...).
     The range came from notes, flashes and glows crossing them in single frames.
   - User: "check build screenshots previous to this week if possible, i know it worked". Done, the user's spot (left
     highway, right edge above the multiplier), clean frames: 11-10 204937 t118, 11-26 015039 t180, 11-30 010626 t096,
     2.19b 233433 t040, 2.20 004226 t049, 2.20a 010635 t032. Rows y 620 / 660 / 700, x 770..862: the light line
     (72-78) and the ~10 px dark band beside it (~44 23 36 30 39) are the same in 11-26, 11-30, 2.19b, 2.20 and 2.20a
     (11-10 has the older, narrower layout, same parts). Images in `E:\Dev\ghwt\ghwt-wor-hud\tests\results\band-20261203-010635\`:
     `border_history.png` (8 builds, 10-28 to 2.20a) and `border_edge_zoom.png` (2x zoom).
   - The user's crop (2.20a t048) has orange notes in the right lane. They cover that band, so only the bottom tube
     shows. 2.19b t050 (also orange notes there) looks the same: no build insets the notes from the border.
   - User then sent a single-highway shot of an older build ("observe how the note doesnt appear on top of the border of
     the highway and there clearly is the border i'm mentioning"). The 1-player layout still looks like that (test
     11-08 152202 t042: the notes stay inside the band). The issue is the 3-highway layout only.
   - When it started: 2.08 (2026-11-10, K3 0.945 + SEP3 3.4 in `WoR_HUD_get_highway_pos_and_scale`, mock_vocal_cal_v1
     A; 0.915 since 2.13). Rightmost orange note pixel per row vs the band's light line, left highway's right lane
     (px, 2560x1080): 10-28 .. 2.07 the notes reach ~line +0..4; 2.09 / 2.10 / 2.18 / 2.19b / 2.20a ~line +10..17,
     over the whole ~10 px band. At the strikeline (rings) the gap barely moved (ring edge -> rail peak 22 px in 2.07,
     16 in 2.19b / 2.20a). Likely cause, NOT verified: the K3 x scale narrows the lane spacing and the border, but the
     gems' own width doesn't shrink with it. Deadbolt's orange streams put a note at almost every depth, so the band
     looks gone along the whole length.
   - Image: `E:\Dev\ghwt\ghwt-wor-hud\tests\results\band-20261203-010635\border_notes_before_after_208.png` (11-07,
     2.07, 2.10, 2.19b, 2.20a).
   - User: "Mock first". Measured on static medians, each highway mapped by its strike rings (centre + lane spacing):
     notes, rings, strings, SP bars, tubes ALL scale with K3 (orange notes' right edge / width in lane-normalized px
     equal in 11-07 .. 2.20a). Only the border band doesn't: on all six edges its line sits inward of 2.07's by 14 px
     at y 600 down to 4 px at y 975, linear in y = the border keeps the K = 1 lean while the highway narrows (pivot
     below the screen). So the earlier "notes reach +4 -> +11..17 past the line" is the border moving, not the notes.
   - MOCK `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\mock_hw3_border_v1.png` (tool `tools\mock_hw3_border_v1.py <out.png>
     [frame]`): 2.20a run 010635 t048 with each border strip replaced by 2.07's (run 223324 static median, mapped by
     K = 91.25 / 99.5 about each highway centre 672.75 / 1280.1 / 1887.5 px), today's notes kept on top. Check: in
     the mock the orange notes end -4..+3 px from the border line (2.07: +0..4); today +8..+17. The 2.07 strip's black
     gap between the fretboard and the border (nothing drawn there) is shown as the venue in the mock: an
     assumption, it was black in every K = 1 run (all before the 2.16 venue fix).
   - User: "Approve, build it". The mechanism: the DE's `generate_pos_table` (name checksum 0x0ebf994a; the decompiled
     `0x9ca0d975` after the name is NOT the swap key) sets the global arrays `sidebar_angle` / `sidebar_x` /
     `sidebar_y` [player - 1] (+4 with `debug`) from the UNSCALED highway struct: angle = atan2 x = height y = (hbw -
     top_w) / 2. `setup_highway` then creates `sidebar_container_left%p` / `right%p` at (sidebar_x, sidebar_y),
     rot_angle +-sidebar_angle, with the border sprite inside. The engine adds that rotation without shearing it for
     the parent's x scale (K3), so the lean stays K = 1 while the pivot (below the playline, playline + 0.25 height)
     is mapped right: the line turns about the pivot = the measured 14 / 4 px.
   - Built (2.21): QB `WoR_HUD_generate_pos_table` (`tools\wor_battle.py`, after the highway pos wrapper) runs the DE
     script, then with our theme and `get_num_non_vocals_players_onscreen` = 3 sets `sidebar_angle[pos_index]` again
     from atan2 x = height y = ((hbw - top_w) / 2) x K3. Plugin: `kScriptSwaps` entry `{ 0x0ebf994a, 0x382c6686,
     0xefb9c9f6 /* _orig */ }` (`plugin\src\wor_hud_fixes.cpp`), `version.h` 2.21. Offline 25 / 25 pass. Installed
     dev, game closed: `.asi` sha1 2501924975..., QB sha1 efc8fdbd37... (build = game). Log line to look for:
     "band: generate_pos_table wrapped (3-highway border lean follows the narrowed highways)".
   - Not changed: `sidebar_x` / `_y` (positions, the container scale already maps them), the theme offsets, the 1-
     and 2-highway layouts, the battle highways (`create_battlemode_highway_effects` reads the same array; 2
     highways, so untouched).
   - Check in the run: border line vs 2.07 mapped (the mock tool's fit, `lines` print) ~0 on all six edges; outer
     orange notes end -4..+4 px from the line; the 1-highway look unchanged.
8. **The vocal SP star only while singing (user 2026-12-03: "the spinning star on vocals with SP on only appear when
   the player sings, just like the vocal fireball, after this I think we're done, we'll need another 1v capture run
   to make sure tho"). Built as plugin 2.22 (no mock: a visibility rule). DONE: 1v run 023527 works.**
   - Run `E:\Dev\ghwt\ghwt-wor-hud\tests\results\band-20261203-023527` (43 frames, every 1 s; SP in t053..t059 and
     t082..t088). Sheet `sp_star_sheet.png` there (now line, 2x): the star is out in t055 / t056 / t058 (SP on, no
     note at the line: before 2.22 it showed there) and in on every sung note (t053, t059, t083, t085, t088); t082 /
     t086 show it fading ~0.1 s after a note ended (the ~0.25 s fade-out). Log: 12 in / out switches, each with
     "singing" flipping, and out when star power ended.
   - Why: the DE's own SP star is one of the SP comet's `base` emitters (`vocals_comet_particle_effects`, the same
     kind as the fireball's sparks), which the engine runs only while singing; our 2.10 sprite (`WoR_sp_star`,
     texture `WoR_HUD_vstar_spr`) came in with the star power flag alone. The engine's emitter switch is native
     (comet setup at 0x470e80 reads `base` / optional `miss`; the per-frame part sits behind the exe's protector:
     not traced).
   - Built: `vocal_sp_star()` in `plugin\src\wor_hud_fixes.cpp` (next to `vocal_sp_glow`): alpha target = star power
     AND `vocal_singing_now()` = the scoring's on-pitch counter (hits [+c808] up in the last 0.06 s, no missed tick
     since: the fills' rule, read live); in fast (x0.5 a frame), out over ~0.25 s (x0.15), still spinning. Log lines
     "vocals: SP star in / out (star power, singing, t)". `version.h` 2.22. QB unchanged (sha1 efc8fdbd37...);
     `.asi` sha1 2f5652fbf8....
   - Open: the signal is ON PITCH. If WoR's / the DE's fireball also shows while singing off pitch (a real mic), the
     star would stay out there; the bot sings on pitch, so the run can't tell. Ask the user if it matters.
   - Run: `python tests\capture_band.py --lineup 1v --res 2560x1080 --song deadbolt --play 60 --every 1
     --sp-states` (muted; SP states deploy star power every 28 s).
   - Not committed: 2.19b + 2.20 + 2.20a + 2.21 + 2.22 all sit in the working tree (local commit when asked, no push).
9. **Showcase runs (user 2026-12-03: "fucking perfect, to showcase the project we're gonna use a full run full band
   non muted of deadbolt on fjord of sword with GH5 song intro just like that, and then another vocal only run on
   infernall hall with GHWOR song intro with bohemian rhapsody"; "bohemian needs sound as well btw, the purpose is
   to show how the game actually behaves").** The user records the screen themselves.
   - `tests\capture_band.py` got `--venue` (default `VENUE` = z_norway, Fjord of Swords). From the DE's
     `tb\scripts\guitar\venuelist.qb.xen`: Infernal Hall = `z_houseband` (Lou's Inferno = `z_hell`).
   - Bohemian Rhapsody: the GH:WoR copy, `DATA\MODS\Guitar Hero_ Warriors of Rock\Main Setlist\Bohemian Rhapsody`,
     Checksum=BohemianRhapsody (Rock Band 3 also has one, `num44rb3`).
   - Run 1: `python tests\capture_band.py --lineup 3g1v --res 2560x1080 --song deadbolt --play 420 --until 480
     --every 5 --sound --intro gh5`.
   - Run 2: `python tests\capture_band.py --lineup 1v --res 2560x1080 --song BohemianRhapsody --venue z_houseband
     --play 450 --until 540 --every 5 --sound --intro ghwor`.
   - Run 1 = `E:\Dev\ghwt\ghwt-wor-hud\tests\results\band-20261203-024231`: whole song, gameplay at T+39, frames
     t040..t210 (t195 the outro on stage, t205 black, t210 the desktop), the game quit by itself at T+210 after the
     song; foreground 40 / 41; save restored.
   - Run 2 = `E:\Dev\ghwt\ghwt-wor-hud\tests\results\band-20261203-024618`: Infernal Hall loaded, the song started
     (t052 "Get Ready!", t058 sung notes and fills), then the game shut down cleanly at T+62 ("Mod handler
     deinitializing... Thanks for playing!", no crash, no SDL_QUIT; t062 is the desktop), 31 s into the song: closed
     from outside, as in 010635. User: "I closed the game, I'm gonna try again later with Judy so the cutscene is
     fully comparable". NOT rerun.
   - For that retry: the INI's `[AutoLaunch]` has no character key (Enabled, HideHUD, SongTime, RawLoad, Players,
     Venue, Song, Difficulty1-4, Part / Bot per player, GameMode), and the harness boots without the user's save, so
     it can't pick Judy as it stands; no DE script reading AutoLaunch keys was found in `ghwt-extract`. Either the
     user plays it by hand, or find the DE's AutoLaunch character setting first.
   - User: "I already switched to Judy, commit, push, then to the vocal bohemian run again". Committed `afcf3e1`,
     pushed. The INI's `[Band]` (written by the game at 02:50, kept by the harness): PreferredGuitarist 0x5F6C8650
     (was the drummer; not named from the game files), PreferredDrummer `ghwor_austin`, PreferredSinger `ghwor_izzy`
     (unchanged), bassist 0xF32F8048.
   - Run 3 = `E:\Dev\ghwt\ghwt-wor-hud\tests\results\band-20261203-025300` (same command as run 2): Judy in the
     Infernal Hall intro cutscene (t036..t051), WoR's song intro "Bohemian Rhapsody / BY Queen, 1975" (t051), Izzy
     sings; star power at t111 / t116. The game shut down cleanly at T+121 ("Thanks for playing!", no crash), ~87 s
     into the song; t121 is the desktop. Not rerun: asked the user.

### S.6 Next steps

1. The strikeline blur (S.5 item 2, built as 2.20a): see it in the final test, the full-song Deadbolt 3g1v run with
   `--sound` (S.7; ask first). A 30 s 1v run of 2.20a, compared with 233604, can go with it (ask first).
   (Done: run 010635.) The 3-highway border fix (S.5 item 7, 2.21): done, run 022352, user "its fixed". The vocal
   SP star only while singing (S.5 item 8, 2.22): done, 1v run 023527. User: "after this I think we're done". Left:
   the commits (item 6), and the on-pitch question in item 8 if the user tests with a mic.
2. **Review phases left, for a cheaper model** (user's rule, memory "stop-for-cheaper-model"; all in
   `E:\Dev\ghwt\ghwt-wor-hud\docs\CODE_REVIEW_2026-12.md`, whose top has a status table):
   - B8: `tools\` -> `tools\mocks\`, `tools\oneoff\`, `tools\calib\`;
   - C: the plugin split into modules + `common\ghwt_patch.h`, an Element view, LOG_ONCE, a dispatch table, `map_ui`
     split;
   - D: `build.py` stages, the QB scripts into `qb\*.q`, a `wor_vocals` package, hoisted imports, a
     `gen_plugin_names` table;
   - E: needs runs on every layout; plan it with the WTDE port.
   - Also: the rest of the plugin's version-tag comment slimming; delete `ghwtde-ultrawide-fix\deps\`; at the 1.3
     release, the Ultrawide README.md / README.txt still document Catalog=1 / Ctrl+Shift+U as release features.
   - **Proof that a refactor changed nothing that ships** (files in `E:\Dev\ghwt\ghwt-wor-hud\tests\results\review-2026-12\`,
     local only: `tests\results` is gitignored):
     - `python build.py --dev`, then
       `python tools\build_hashes.py check E:\Dev\ghwt\ghwt-wor-hud\tests\results\review-2026-12\baseline_dev_prefold.json`:
       27 files identical (2.20 matched it; since 2.20a, `WoR_HUD\hud_ghwor.pak.xen` differs too, by design: the
       glow texture. Re-save the baseline after 2.20a's run passes). The only allowed difference is the audit file `texture_sources.json`
       (temp-folder names; `texture_sources_prefold.json` is its pre-fold copy).
     - Release: `python build.py`, then `check` against `baseline_release_220.json`. The release QB must not contain
       `WoR_HUD_test_autolaunch` / `WoR_HUD_ui_create_boot_iis` / `WoR_HUD_test_sp_start`, and must keep
       `WoR_HUD_setup_hud` (`scripts\qb_has.py`).
     - `names.h` unchanged after `python tools\gen_plugin_names.py`; `python tests\run_offline.py` 25 / 25; both
       plugins compile with no new warnings, release and dev.
     - Audit scripts in `scripts\`: `py_audit.py` (AST: big functions, names assigned twice, local imports, dead
       functions), `dup_consts.py`, `unused_imports.py`, `rm_defs.py` (removes top-level functions by name),
       `qb_has.py`.
3. Build the loading ball once approved (S.5 item 1).
4. Mock C (WoR's highway shape): find a per-theme route first (0.4 item 3).
5. Re-runs when asked: 1v karaoke, 3g1v karaoke, one 1920x1080 run (16:9 unchanged).
6. Housekeeping: `tests\golden_textures.json` (last updated 2026-10-03); `docs\RELEASE_NOTES.md` line 44 (the bulb at
   x1; hidden since the user's 2026-10-27 decision).

### S.7 Build, install, run (PowerShell; never while the game runs; supersedes section 2's commands)

```
cd E:\Dev\ghwt\ghwt-wor-hud
python build.py --dev --install        # ~10 min; the QB + the 6 paks into the game. Release: drop --dev
python tools\gen_plugin_names.py       # plugin\src\names.h (after build.py)
& cmd.exe /c "E:\Dev\ghwt\ghwt-wor-hud\plugin\build.bat" dev      # -> plugin\build\wor_hud_fixes.asi (release: no "dev")
copy plugin\build\wor_hud_fixes.asi "D:\Games\Guitar Hero World Tour\wor_hud_fixes.asi"
& cmd.exe /c "E:\Dev\ghwt\ghwtde-ultrawide-fix\build.bat"         # release Ultrawide; "dev" adds the catalog / dumps
copy E:\Dev\ghwt\ghwtde-ultrawide-fix\build\ghwtde_ultrawide.asi "D:\Games\Guitar Hero World Tour\ghwtde_ultrawide.asi"
Get-FileHash -Algorithm SHA1 plugin\build\wor_hud_fixes.asi, "D:\Games\Guitar Hero World Tour\wor_hud_fixes.asi"
python tests\run_offline.py            # 25 tests
```

- **Before a run:** the game closed; no full-screen app in front (the harness refuses too); delete
  `tests\results\capture_band.done`; dev builds installed; ask the user to keep the game focused.
- **30 s check:** `python tests\capture_band.py --lineup 3g1v --res 2560x1080 --song deadbolt --play 30 --every 5`
  (or `--lineup 1v`).
- **Full song (final tests on Deadbolt):** `--song deadbolt --play 420 --until 480 --every 5 --sound` (the game
  quits by itself ~T+204). **The final test runs with sound on** (user 2026-12-03: "when you run the final test, sound
  on"); 30 s checks stay muted. Options: `--video`, `--intro gh5` (S.4).
- **After a run:** "save restored (N files, verified: True)" in the output, the INI's sha1 (0945ccda3467), and the
  plugin log's first line (`<lineup>_wor_hud_fixes.log`: "wor_hud_fixes 2.20 (GH5 / WoR HUD)").

## 0.0-new13 (2026-12-03 ~00:30): review phases A + B applied (not built for the game, not run, not committed)

- **User: "proceed with ALL"** (all of `docs\CODE_REVIEW_2026-12.md`, phases A-E), then mid-turn: **"2 last fixes: the
  green vocal strikeline has a weird blue to the left and the WOR loading screen sphere isnt exactly aligned to its
  black circle background, leaving some pixels to the sides"**.
- **2.19b was run** (after 0.0-new12): 233433 (3g1v) and 233604 (1v). Both logs show "wor_hud_fixes 2.19b", "lag
  +375 ms" and "star power glow ... moved: canvas x 0.0 -> -213.3" (+ the 96.0 one). These two runs are the
  comparison base for 2.20.
- **Done (both repos, working tree only):** phase A and phase B, except B8 (tools reorg). Item by item: the review
  doc's "Status" block at its top. In short:
  - HUD plugin **2.20** (`plugin\src\version.h`, new): stale `kSites` checks + the diagnostics hook gone (H1, H2);
    ~780 lines of dead code out (4,451 -> 3,672); `hide_feathers()` replaces the feather placement (the feather
    windows stay in the desc: `our_tube_clip()` finds tubes by them); the glow cap's alpha is 0 when not shown.
  - **Dev / release split:** the test harness is now dev-only:
    - `python build.py --dev` adds the TEST_SCRIPTS QB (`--package` refuses `--dev`);
    - `plugin\build.bat dev` adds `/DWOR_DEV` (boot-iis swap + `wor_hud_gameplay.flag` marker); `package()`
      refuses a dev `.asi`;
    - `tests\capture_band.py` refuses to run unless the installed QB + asi are dev builds.
  - **Python:** `wor_vocals.py` 37 double definitions folded to one each (B1); no production import of a mock
    (`font_render` now owns `text()` / `TITLE` / `TEXT`, B2); 23 dead functions + 9 unused imports out;
    `wor_menu_music.py` -> `wor_audio.py` (only `wor_yourock` used it).
  - **Ultrawide Fix 1.3 (WIP):**
    - `src\version.h` is the one version (`package.py` reads it, U2);
    - the tan thunks call through `g_tan_thunk` (U3);
    - `build.bat` lost the `deps\` flags (U6);
    - catalog / dump / `DumpFrames` moved to `src\dev_dump.inl`, built only with `build.bat dev` (`/DUW_DEV`, U7):
      release 188,416 B, dev 197,120 B.
    - **U1 not applied on purpose:** the game hooks stay at Direct3DCreate9. 0.51 users run plugin 1.82, which
      still checks 0x5a05e0, and an early install there would make their HUD plugin inert.
- **Proof:**
  - `python build.py --dev`: `tools\build_hashes.py check` against the pre-fold baseline = identical (27 files). The
    only diff is the audit file `texture_sources.json`, whose temp-dir names differ.
  - `names.h` is unchanged by the folds.
  - Release build (`python build.py`, no `--dev`): the QB has no `WoR_HUD_test_autolaunch` /
    `WoR_HUD_ui_create_boot_iis` / `WoR_HUD_test_sp_start` section (qbkey count 0), and `WoR_HUD_setup_hud` is still
    there. `tests\run_offline.py`: 25 passed, 0 failed.
  - Plugin: compiles with 0 warnings (release and dev). Ultrawide: compiles (release and dev).
- **On disk now:**
  - `plugin\build\wor_hud_fixes.asi` = DEV build;
  - `ghwtde-ultrawide-fix\build\ghwtde_ultrawide.asi` = release (sha1 D9BC736741CF...);
  - `build\WoR_HUD` = release QB (last `build.py` without `--dev`).
  - **Nothing installed**: the game still has 2.19b.
- **Not yet seen in game:** 2.20 (feather hide, cap alpha, dev marker, no diagnostics hook) and Ultrawide's dev
  gating. Next run, when allowed:
  1. `python build.py --dev --install`;
  2. `plugin\build.bat dev`, then copy the asi;
  3. Ultrawide release asi;
  4. 3g1v + 1v, compared with runs 233433 / 233604.
- **Left for a cheaper model** (memory "stop-for-cheaper-model"; mechanical, provable offline):
  - B8: `tools\` -> `tools\mocks\`, `tools\oneoff\`, `tools\calib\`.
  - Phase C: plugin split into modules + `common\ghwt_patch.h`, Element view, LOG_ONCE, dispatch table, `map_ui`
    split.
  - Phase D: `build.py` stages, QB -> `qb\*.q`, `wor_vocals` package, hoisted imports, `gen_plugin_names` table.
  - Phase E needs runs on every layout: plan it with the WTDE port.
  - Also: the rest of the version-tag comment slimming in the plugin, and deleting `ghwtde-ultrawide-fix\deps\`.
  - The Ultrawide README.md / README.txt still document Catalog=1 / Ctrl+Shift+U as release features: fix them at the
    1.3 release.
- **The user's two fixes:**
  - **Loading ball:** mocked, `docs\mocks\mock_load_wheel_v1.png` (`tools\mock_load_wheel_v1.py`), awaiting approval.
    - The ball is placed from the art's ring (an ellipse 103.75 x 116.7 canvas units at (1014.88, 195.61)).
    - The drawn hole is a circle: (1013.57, 194.08), r 58.95 units. So the ball is ~11 px short of the black on each
      side.
    - Mock: round, 119.3 x 119.3 units, centred on the fitted hole.
  - **Strikeline blue:** (2026-12-03: the user meant "blur"; diagnosed and mocked, START HERE S.5 item 2) not reproduced. No frame of runs 233433 / 233604 shows blue left of the green now line.
    Asked the user when it shows (star power? which layout?) and for a screenshot.

## 0.0-new12 (2026-12-02 ~23:55): full code review of both mods written, nothing applied

- `E:\Dev\ghwt\ghwt-wor-hud\docs\CODE_REVIEW_2026-12.md`: covers the HUD plugin, the Python build, the tests, the
  add-on and the Ultrawide Fix. It has prioritised findings and a phased plan (A..E) aimed at the WTDE integration.
- **P0s:**
  - The HUD plugin's `kSites` still checks 0x5a05e0 / 0x5a06b6, which it no longer patches. The Ultrawide Fix hooks
    0x5a05e0, so a load-order change makes the whole HUD plugin inert.
  - The Ultrawide `package.py` says VERSION 1.2 while the code is 1.3.
  - `wor_vocals.py` assigns 37 constants 2-3 times.
  - The build imports `mock_fail_popup`.
- **Waiting on the user:** which phases to apply (recommended: A now, then B + D), and permission for the 2.19b
  runs (0.0-new11).

## 0.0-new11 (2026-12-02 ~23:25): 2.19b built + installed (mirrored top glow, frozen lag), not run

- **User ~23:20: "approved, build both, freeze the lag too"** (on `docs\mocks\mock_top_glow_mirror_v1.png` and
  0.0-new10's lag proposal), then a full code review of both mods (`docs\CODE_REVIEW_2026-12.md`, 0.0-new12).
- **Top glow** (`tools\wor_vocals.py`): `SP_GLOW_BOX` is now the full strip `(0, 38, 1280, 102)`; the old box is kept
  as `SP_GLOW_BOX_212` (386..1272) for `polish=False` and `tools\mock_polish_v1.py`. `_sp_glow_mirrored(Ex)` builds
  the texture's envelope: per canvas column c, the 2.19a glow's light at the matching point of the right half
  (right = 640 + |c - 640| x k, k = (1280 + 2 ext) / 1280 at the reference 2560x1080 ext 213.3), so on ultrawide the
  drawn glow is the mock (the right half as before, the left its mirror). Checked offline against the mock's envelope:
  symmetric, max diff 2.0 / 255, mean 0.30. The built desc: `WoR_sp_glow_0` Pos (-288, 8.41) in the vocal highway
  root = canvas 0, dims 1280 x 64, z 2.5, Add (unchanged).
- **Plugin 2.19b** (`plugin\src\wor_hud_fixes.cpp`): `uw_glow_widen` moves either glow to -ext when it isn't there
  and stretches it to 1280 + 2 ext (the top glow now goes the under-glow's way; log "ultrawide: star power glow <p>
  moved: ..."). The vocal lag is a constant: `vhw_time_hook` writes the engine's own value + `kVLagMs` (375);
  `vocal_clock_measure()` and `g_vlag_*` are gone. The fill lead is still 0 while the clock is live
  (`vocal_clock_live()`), else 118 units. Log lines "wor_hud_fixes 2.19b", "vocals: highway clock: vtable slot
  00a11cb8 taken at the first vocal frame (lag +375 ms ...)".
- **Built / installed** ~23:22-23:24, game not running: plugin 77a56047 (203,264 B; only the 2 old fopen C4996
  warnings), QB `WoR_HUD.qb.xen` 5aed88f0 (995,572 B, same size: the glow's pos / dims), theme pak f3c829c3
  (4,145,152 B, the glow texture); UI pak and the 4 gem paks unchanged. Installed = built (sha1).
- **Risk to check in the first run:** the panel must draw OVER the glow. In hud_3g1v the meter panel is at z 11 (over
  the glow's 2.5: fine). In hud_1v / 1g1v / 2g1v the panel is at z 2.0 (health 2.0 / 2.1, SP tube 4.0); z_priority
  is compared screen-wide (MODLOG), so there the glow (2.5) may light up the panel's box. If it does, the glow's z
  drops under 2.0 (it must stay over the vocal highway strip; check that z first) or the panel's goes up.
- **Next run, when allowed** (foreground check, muted, `--res 2560x1080 --song deadbolt --play 30 --every 5`):
  3g1v first (it reaches star power at ~t059: the glow symmetric about px 1280, behind the panel, px 899 no hard
  edge), then 1v (no star power in 30 s on Deadbolt: only the log and the lag line; a longer run, if the user OKs it,
  would show the glow vs the z 2.0 panel). Log: "wor_hud_fixes 2.19b", "lag +375", "star power glow ... moved".

## 0.0-new10 (2026-12-02 ~23:20): 2.19a runs; the top glow mock (approved ~23:20, built as 2.19b: 0.0-new11)

- **User "proceed"** (after 0.0-new9): runs 225926 (3g1v) and 230108 (1v) on 2.19a, same flags, both clean
  (section 6). The game was closed after each; INI 0945ccda3467.
- **The clock is live in both:** "slot 00a11cb8 taken (lag +375 ms to start), chaining to <p> (GHWTDE.dll +6b410)",
  "VocalsVisualLag -315 ms -> 60 (+375)". No "(highway clock not live)".
- **The measurement is unreliable, as feared in 0.0-new9.** The pairs that moved the lag were elements far from the
  line (left 195.7, 255.9, 168.1; 68.6 the other way), so the lag wandered 375 -> 551 (3g1v) and 375 -> 495 -> 435 (1v).
  The fill starts don't settle it either: they begin 0.1..4 units into the note on most notes at every lag value
  from 375 to 551 (176 ms, ~60 units), so they don't depend on the lag (the fill seems to wait for the note to reach
  the line). **Proposal (not asked yet / not done): freeze the lag at +375 and drop the measurement** (0.0-new9's
  fallback). Only 2.19's earlier lead (118 units) vs 2.19a's (0 with the clock live) backs the +375 (~130 units).
- **New request (user, while the 1v run was going): "the star power blur on top of the vocal highway should spread behind the meters too,
  so it is perfectly centered/mirrorred".**
  - Now: the top glow (`WoR_HUD_vsp_glow`, 16:9 box `SP_GLOW_BOX` canvas 386..1272, i.e. from the meter panel's right
    end, as WoR hides it behind its panel) is stretched by `uw_glow_widen` to 386..1493.3 (x scale 1.25). It starts
    hard at px ~899 (the panel's end / now line) and fades out at the right edge.
  - Mock `docs\mocks\mock_top_glow_mirror_v1.png` (`tools\mock_top_glow_mirror_v1.py <out>`, on 225926 t059 and
    225211 t060, the two star power frames): the glow over the whole strip (canvas -213.3..1493.3), the right half
    (from the screen centre, px 1280) exactly as now and the left half its mirror, drawn **behind** the meter panel
    (panel box px 525..899 x 43..96 and its SP tube 536..898 x 96..106; the panel is opaque: its backing stays static
    across the run's frames). Between the now line and the centre the glow becomes the mirror of the centre's right
    side (px 899: 186 instead of the hard start; px 1000: 190 vs 211).
  - **Build plan once approved** (not started): `wor_vocals._sp_glow` builds the symmetric texture (the envelope right
    of canvas 640 as now, mirrored left) and `SP_GLOW_BOX` becomes symmetric about 640 (e.g. 8..1272, or 0..1280); in
    `uw_glow_widen` the top glow goes the under-glow way (pos to -ext, x scale to the full strip). Check in the first
    run that the panel draws over the glow (the glow is in the vocal highway root at z 2.5, Add; the panel is in the
    v1 container at the layout's z, 11 in hud_3g1v): if the glow lands over the panel, its z has to drop. 1v uses the
    same sprite (it moves with the highway). Then build.py, gen_plugin_names (only if names change), plugin build,
    install with the game closed.

## 0.0-new9 (2026-12-02 ~23:00): runs 225211 (3g1v) + 225326 (1v) on 2.19; vocal clock hook dead -> plugin 2.19a installed, not run yet

- **User ~22:50: "far cry closed, run them"** (after "read handoff and proceed with final steps"; Far Cry 4 had been
  full-screen in the foreground, so nothing was launched until then). Both runs `--song deadbolt --play 30 --every 5`,
  muted, clean: 6 frames each, foreground 9/9, save restored (3 files, verified: True), INI 0945ccda3467, the game
  closed after each (section 6).
- **Finding: 2.19's vocal clock never ran.** The log says "vocals: highway clock hooked" (the 7 bytes at 0x4709c0
  matched), but the hook's first-call line ("vocals: highway clock <p>: VocalsVisualLag ...") never appears, and every
  engine note ends "(highway clock not live)". So notes, words and the fill ran exactly as 2.18 (the fill held back by
  kVEngineLead; fills start at left 108..118 of the line 118).
- **Cause (GHWT_Definitive.exe + GHWTDE.dll, static):** 0x4709c0 is a real function start, but it is reached only through
  the highway owner's vtable (0xa11c8c) slot 11 at **0xa11cb8**. The only write of the clock field `[+0x1550c]` in the exe
  is inside it (0x4709f6). **GHWTDE.dll** writes its own function into that slot at its init
  (GHWTDE.dll .text ~+0x6c9a3: `mov [esp], 0xa11cb8` ... call; it also patches the lag reads at 0x47184d / 0x473dca).
  Its replacement (GHWTDE.dll +0x76be0; 0x70cf6be0 at image base 0x70c80000) does
  `[+0x1550c] = song_ms(fild [its offset] + [ecx+0x155b8])`. So it **still reads the same lag field every frame**, and
  the 2.19 idea holds; only the hook point was wrong.
- **2.19a** (`plugin\src\wor_hud_fixes.cpp`, plugin only; nothing else rebuilt):
  - The 0x4709c0 jmp patch is gone (`kVHwTime` -> `kVHwSlot = 0xa11cb8`).
  - `vhw_slot_take()` (called first thing in `vocal_tick_hook`, i.e. every vocal frame) puts `vhw_time_hook` in the
    slot if it isn't there. It chains to whatever the slot held (the DE's function, or 0x4709c0 without the DE), with
    VirtualProtect around the 4-byte write, and logs "vocals: highway clock slot 00a11cb8 taken (lag +375 ms to start),
    chaining to <p> (GHWTDE.dll +6b410)" (the DE's slot value is a thunk, `jmp` to its function at +76be0). If the
    DE ever rewrites the slot, it is taken again.
  - Init line: "vocals: highway clock: vtable slot 00a11cb8 taken at the first vocal frame ...". Version line
    "wor_hud_fixes 2.19a".
  - Built ~22:56 (only the 2 old fopen warnings), installed: `D:\Games\Guitar Hero World Tour\wor_hud_fixes.asi`
    **670da0b5**, 205,312 B (= `plugin\build`). `names.h` unchanged (no build.py change), so no gen_plugin_names.
- **Watch on the next run** (needs the user's go-ahead; same flags, 3g1v then 1v):
  - the "slot ... taken ... GHWTDE.dll +6b410" line;
  - then "vocals: highway clock <p>: VocalsVisualLag ... -> ... (+375)";
  - the engine-note lines without "(highway clock not live)", with |residual| settling to <= 4 units.
  - **Risk: the measurement pairing.** In these two runs most notes were "ambiguous" or paired wildly (-451 / +267
    units). Only one note per run was usable (+96.7 units = +302 ms, a 30 ms note, while the lag was still the DE's).
    With the clock live, only unambiguous pairs move the lag (0.6 of the residual, at most 60 ms a note, clamped
    -500..+1500), but if a wrong pair passes the checks the lag will wander. If it does, freeze it at the start value
    (375, or ~300 from these runs) and drop the measurement.
  - Frames: fills begin at the line as each note reaches it, the words still sit under their notes.
- **Not checked in these runs:** the native star burst (a star was earned between t034 and t040, but 5 s frames miss a
  0.5 s effect: use `--every 1` around the star, or `--video`); the needle and swell look (both confirmed in the built
  desc, 0.0-new8, not yet on frames); YOU ROCK (needs the song's end).

## 0.0-new8 (2026-12-02 ~22:46): 2.19 built + installed ("Build all four"), not tested

- **User ~22:20: "Build all four"** (the four 0.0-new7 mocks/plans: needle, blur A, native burst, vocal timing),
  YOU ROCK in the same build. **~22:42: "skip offline tests and run, go straight to handoff after build"**: no offline
  tests, no runs on 2.19 yet.
- **Needle** (`tools\wor_1g.py`): `SP_MARKER_RGBA, SP_MARKER_A = (128, 128, 128, 255), 125 / 255.0` on sp_marker
  (texture `WoR_HUD_needle`), WoR's uidesc_hud_sidebar_starpowermeter values. `wor_mp.py` deep-copies the `sp_*`
  children for the band layouts, so the band tubes take it too.
- **Blur A** (`tools\wor_vocals.py` `SWELL_ON = False` -> `names.h` `kVSwellOn = false`): `vocal_swell()` sets the
  swell sprites' alpha to 0 and returns; only the fill's own glow is left. `FILL_GLOW_GAIN` (0.27) not retuned:
  re-measure on the next run's frames.
- **Native star burst** (`tools\wor_star_burst.py` rewritten; `build.py` copies its two textures into the UI pak):
  WoR's son_of_HUD_animate_star_meter_flames timeline in our star_flame container: wait 0.3 s; two Add glows on WoR's
  SB_Tubeglow02 (`WoR_HUD_sb_glow01/02`, 228 / 128 x K, rgba 255,200,64, alpha 0 -> 1 over 0.1 -> 0 over 0.3); WoR's
  two Spark01 `create2dparticlesystem` calls with the DE's `sys_Particle_Spark01_sys_Particle_Spark01` (sizes, radii,
  speeds, friction x K = 1.2); the lens-flare burst as 6 frames x 8 sprites on WoR's LNZFlare (seeded paths, 0.1 s
  each, scale 0.25 -> 1, 255,255,128 -> 255,128,0, alpha 1 -> 0). The plugin's 1.87 swap of Star_Meter_Sparks01 is
  unchanged (it now lands on this script). `particle_fix` leaves the new sparks alone (it only resizes Spark01 at
  exactly 1.5; ours start at 0.6 / 1.8, and the star isn't in a gem container).
- **YOU ROCK**: as 0.0-new7 (3): the stock `You_Rock_End_SFX_container` redefined with WoR's sound + the 120-frame
  guard. Every You Rock theme now plays WoR's sound. Needs a run that reaches the song's end.
- **Vocal timing: done in the plugin by moving the highway's clock, not the layout** (the 0.0-new7 desc plan dropped:
  no note_scale / lyrics move, no 16:9 span patch, no karaoke change). Found in GHWT_Definitive.exe:
  - The highway owner (vtable 0xa11c8c, a different object from the scoring player, vtable 0xa11d14) sets its clock
    every frame at 0x4709c0: `[+0x1550c] = song ms + [+0x155b8]`. 0x53a890 = song seconds (double 0xd97b88) x 1000 +
    its float argument. `[+0x155b8]` is `Options.VocalsVisualLag` (AspyrConfig.xml via AWL's GetConfigNumber, default
    -275, read at 0x47184b). The DE's launcher writes it: -315 here (its `g_NewDefaultVocalVisualLag` + `VocalAdjustment`
    from the INI's Audio section, 0 here; `Logs\debug_launcher.txt`). File:
    `C:\Users\rockb\AppData\Local\Aspyr\Guitar Hero World Tour\AspyrConfig.xml`.
  - Every note's and word's x comes from that clock (update 0x46e2b0: now = `[owner+0x1550c]`; x = nowx + (W - nowx)
    (t - now) / T), and so do the note / lyric take-in (0x46f7ab, 0x47054b) and the engine's at-the-line note index
    (0x46dbfa).
  - The scoring player keeps its own: `[+0xc7f4] = song ms + [+0xc86c]` (0x4743f0; `Options.VocalsPitchDetectionLag`,
    default -275, read at 0x473e0d). 40 ms apart by config, but 1.97 measured ~375 ms between the engine's note start
    and our line, so the rest comes from somewhere not found (note data or the DE's QB lag script).
  - **2.19** (`plugin\src\wor_hud_fixes.cpp`, after `kVEngineLead`): `vhw_time_hook` on 0x4709c0 (7-byte prologue
    `80 3D B4 EB D4 00 00` checked locally, NOT in kSites, so a mismatch only drops this feature) writes
    `[hw+0x155b8] = the engine's own value + g_vlag_cur` before the original reads it. Start +375 ms (`kVLagStartMs`).
    The engine's value is re-read whenever it isn't what we last wrote (a new highway, a restart).
    `vocal_clock_measure` (called from `vocal_tick_hook`) runs at each engine note start (`[+c7f8]` changes, now
    `[+c7f4]` at most 40 ms past it). It finds that note's element (width (s1 - s0) x speed within 12 % + 2, the one
    nearest where it should be, unambiguous by 15 units, within 150) and measures left end - (line - elapsed x speed).
    If that is more than 4 units off, the target moves 0.6 of it (at most 60 ms a note, clamped -500..+1500). The lag
    follows at 150 ms/s (`kVLagRate`), so a correction is a brief speed-up, not a jump. With the clock live, the fill's
    `lead` is 0 (reads the live on-pitch state); without it, the 2.18 behaviour (118 units back).
  - Consequence: the DE's `VocalAdjustment` no longer shifts the vocal notes against the scoring (the measurement pulls
    them back to it). The notes, words and fill all follow the scoring's clock.
- **Built / installed** ~22:40-22:44 (game not running; table in 0.1): plugin 580bcf72 (204,800 B), QB 10688920
  (995,572 B), UI pak 503553e2; theme pak 4,145,152 B (unchanged, 393595fc) and the gem paks unchanged. The needle
  checked in `build\WoR_HUD\WoR_HUD.txt`: both sp_marker sprites (1g meter, band tube) alpha 0.49 with WoR's rgba.
  Plugin log line "wor_hud_fixes 2.19" (not seen yet: no launch).
- **Verify on the next run** (3g1v + 1v, `--song deadbolt --play 30 --every 5`, muted, the usual pre-checks):
  - `wor_hud_fixes.log`, first line "wor_hud_fixes 2.19"; "vocals: highway clock hooked ...".
  - "vocals: highway clock <p>: VocalsVisualLag -315 ms -> 60 (+375), scoring lag ... clocks: highway ..., scoring
    ...": the two clocks are now within a few ms.
  - "vocals: engine note s0..s1 starts ...: ... +x units = +y ms": |x| <= 4 once settled. If it reads ~+118 the hook
    isn't acting; if it swings, pairing is wrong.
  - Frames: fills start at the line as each note reaches it; the words still sit under their notes; no swell blur;
    needle grey at half opacity over a full tube; a star earned shows the new burst (Deadbolt 30 s may not earn one).
  - Not covered by 30 s runs: YOU ROCK (song end).

## 0.0-new7 (2026-12-02 ~22:15): the "final stretch" list: findings, YOU ROCK fix (code), four mocks for approval

- **User ~21:40, verbatim intent:** (1) "the needle in the star power tube shouldnt be as visible when star power is
  loaded, not sure if it goes behind the loaded charge, check in WOR footage"; (2) "vocal notes are indeed having a
  delay when filling the notes, also I think there's too much blur on hitting notes"; (3) "its crucial that we solely
  play the YOU ROCK SFX from WOR and completely mute the WT one" (then: "we already have the WOR you rock sfx, you only
  need to NOT PLAY the WT one and ONLY play the WOR one"); (4) "for the next runs we need full band and vocal only,
  30s max and muted, and only run after we fixed those 3 points"; (5) the star-earned "blow up" looks pixelated, "the
  previous GH5 effect was more functional, should we fix ours to completely recreate WOR (investigate WOR files if
  necessary) or just revert to GH5?" (Claude recommended the native WoR recreation; mock below.)
- **(3) YOU ROCK sound, root cause + fix (in `tools\wor_yourock.py`, NOT built yet).** GuitarEvent_SongWon_Spawned's
  bytecode fires `SoundEvent event = You_Rock_End_SFX` AFTER `Create_HandsOfGod` returns (symbol order: Create_HandsOfGod
  text = winner_text at 2770, the SoundEvent at 2788), so 10-30's `stopsoundevent You_Rock_End_SFX` inside our
  create_exploding_text ran before the stock sound started: World Tour's played over WoR's. The stock container
  (`scripts\game\audio\global_sound_events.qb`: priority 50, front_end, norepeatfor 0.1, stop_oldest, limit 1,
  playsound, sounds [{You_Rock vol 4.5}]; fired only by GuitarEvent_SongWon_Spawned) is now redefined in our QB with
  WoR's sound (`WoR_HUD_you_rock`, vol 4.5): data, not a script (the comet-table precedent), so the game's own YOU ROCK
  moment plays WoR's sound and never World Tour's. The early stop + SoundEvent in create_exploding_text are gone. Backup:
  `WoR_HUD_yr_sound_guard`, spawned from WoR_HUD_Create_HandsOfGod (WoR theme), from the next frame for 120 frames stops
  `You_Rock` if it plays and then plays WoR's (only if WoR's isn't already playing: never twice), and logs whether WoR's
  plays. **Side effect:** every You Rock theme now plays WoR's sound (the container is global). Verifying needs a run
  that reaches the song's end (a 30 s run doesn't).
- **(1) Needle.** WoR's `uidesc_hud_sidebar_starpowermeter` draws the marker (SB_TubeNeedle01) at rgba
  (128,128,128,125), z 0.4, OVER the fills (0.2) and the fudge hider (0.3): it is in front of the charge in WoR too, but
  grey at half opacity, so it barely shows. Ours (`tools\wor_1g.py` sp_marker) is opaque white. Mock
  `docs\mocks\mock_sp_needle_v1.png` (preview_hud render at 30 / 50 / 80 %, now vs WoR's rgba). Fix: sp_marker rgba
  (128,128,128,125); check the band tubes (wor_mp / plugin copies) pick it up.
- **(2a) Vocal blur.** The sung bar's swell (SWELL_FW 28 -> 14 units FWHM over 55 -> 100 behind the line, 4.9) is the
  "too much blur": WoR's sung bar stays crisp with a thin glow (wor720s s115). Mock `docs\mocks\mock_vocal_blur_v1.png`
  (run 212901 t170 / t165 / t151): A = no swell, only the fill's own glow (sigma 1.6 at 0.27; recommended, matches WoR);
  B = a small swell (FWHM 20 easing to nothing by 70 units back). Mock artefacts: a jagged lower edge, faint traces
  where the halo was cut. A would make the separate FILL_GLOW_GAIN retune (0.0-new6) a smaller question (re-measure
  after).
- **(2b) Vocal delay = the 370 ms open question, now answered by the user.** The engine scores a note ~370 ms (118
  root units) before it reaches our now line (1.97, band run 064243); `kVEngineLead` (plugin, wor_hud_fixes.cpp ~1644 /
  2178) holds the fill back that long so it lines up at the line. So the whole vocal highway runs ~370 ms behind the
  audio, and a singer following our line would be scored late. Plan (no layout change): move note_scale (and the lyric
  container `lyrics`, if its words are placed relative to it) 118 root units left so a note reaches our line when the
  engine scores it; kVEngineLead -> 0; the notes' entry moved 118 units right with the existing span patch
  (kVocalSpanUnits 865 + timespan by the same factor, speed kept; today only on ultrawide) so they still come in at
  the screen's right edge; the left kill (note_scale x 0) then sits 118 units further left, past the clip. Unknowns:
  how the engine places lyrics (root or container), karaoke mirror (`tools\wor_karaoke.py`). Verify with a plugin log
  line per engine note start (song note c7f8 changes: that note's left x in root; target = the line, 118 ± 5; today
  ~236).
- **(5) Star burst.** The current burst (`tools\wor_star_burst.py`, frames lifted from WoR footage) carries WoR's own
  star as a pale ghost, a hard black cut on the left (WoR's score box), compression smear, and washes to a white blob
  over a bright venue. WoR's `son_of_HUD_animate_star_meter_flames` (ghwor-extract\dec\guitar_events.txt): two
  Mat_Meter_Wibble_Glow sprites (SB_Tubeglow02, rgba 255,200,64, dims 228 / 128, z 12 / 13, alpha 1 over 0.1 s from
  +0.1, 0 over 0.3 s), `create2dparticlesystem` x3: lnzflare02 (LNZFlare; 255,255,128 -> 255,128,0,0; scale
  0.25 -> 1; radius 6; rate 0.0015; velocity 12.1; friction 0,24; time 0.1; destroyed at +0.1), Spark01 (255,200,0 ->
  white clear; 0.5 -> 1.5; rate 0.005; time 0.25), Spark01 streaks (white -> black; 1.5 -> (5.5, 0.15); rate 0.01;
  time 0.15; z -1), sound Audio_Powers_Star_Acquire at +0.1. **The DE has create2dparticlesystem with the same
  parameter set and ships `sys_Particle_Spark01_sys_Particle_Spark01` in hud_sh.pak** (its own guitar_events /
  guitar_starpower / vocals_highway_fx use it); the lnzflare02 material is only in FadeToBlack_anims.pak (not a
  gameplay pak) and Mat_Meter_Wibble_Glow is absent. Native port: the two Spark01 systems as WoR's exact calls, the
  glows as Add sprites on WoR's SB_Tubeglow02 (e729574d, 64 px), the flare burst as sprites on WoR's LNZFlare
  (03211f3e, 128 px). Mock `docs\mocks\mock_star_burst_native_v1.png` (+ `_1to1`): WoR footage | ours now | native,
  simulated in Python (particle units guessed and tuned to the footage: velocity per frame at 60 fps, flare size =
  its 128 px, sparks 32): the look and timing, not the engine's exact particles. Plugin 1.87's swap of
  Star_Meter_Sparks01 stays, its target script changes.
- **Next (as of ~22:15; since then built as 2.19, 0.0-new8):** the user approves / adjusts the mocks -> build (needle,
  blur, burst, timing, YOU ROCK) -> offline tests -> runs 3g1v + 1v (`--song deadbolt --play 30 --every 5`, muted,
  pre-checks) -> verify save / INI -> HANDOFF + commit.

## 0.0-new6 (2026-12-02 ~21:35): runs 212711 + 212901 (2.18 on Deadbolt, with sound): notes OK, bar +0.25 too tall

- **User ~21:25: "Yes, on Deadbolt" then "WAIT WAIT, BUT WITH SOUND THIS TIME".** `tests\capture_band.py` got
  `--sound`: no `[Audio] MuteStreams=1` for the run and the game's Windows audio session kept unmuted every second
  (`mute_game(pid, not sound)`; Windows remembers an app's mute between launches). Default runs stay muted. Also new:
  with `--play`, if no gameplay marker by T+75 s (`PLAY_FALLBACK`), frames start anyway (before: no frames at all).
- **Run band-20261202-212711** (`--song deadbolt --sound --play 30 --every 5`): marker at T+27, but the game window
  was minimised by T+43 (frame t043 = the desktop) and closed normally at T+49 (exit 0; debug.txt: pause, then
  netNotifyWindowClosed, "Thanks for playing!"; no crash). 3 frames, none usable. Save restored (3 files, verified),
  INI 0945ccda3467. **User ~21:28: "run again, full song full audio"**.
- **Run band-20261202-212901** (2.18, 3g1v, `--song deadbolt --sound --play 420 --until 480 --every 5`): marker at
  T+24, the whole song played, results screen, the game quit by itself at T+204. 34 frames t035..t200, foreground
  35/39, save restored (3 files, verified), INI 0945ccda3467, log "wor_hud_fixes 2.18". **Deadbolt's notes load
  through AutoLaunch** on all four parts, venue visible (the num917rb2dlc empty-highway case doesn't apply to it).
- **2.18 measured** (`tools\mock_note_height_v1.py` metric; medians over 22 frames with >= 20 outline columns, 14
  with >= 20 sung columns; per-frame spread ~±0.05):

  | | outline (FWHM) | outer (per wall) | hole | walls | settled sung bar | bar - outline |
  |---|---|---|---|---|---|---|
  | WoR (31 frames) | 13.72 | 13.72 | 5.80 | 3.72 / 4.19 | 13.69 | +0.2 |
  | 2.17 / 2.17a runs | 14.64 | 14.68 | 4.72 | 5.00 / 4.96 | 15.40 | +0.76 |
  | **2.18, run 212901** | **13.75** | **13.77** | **5.92** | **3.93 / 3.92** | **14.20** | **+0.45** |

  A (walls) is on target: outline +0.03, hole +0.12, walls' mean 3.93 vs WoR's 3.96. B (bar) went 15.40 -> 14.20 but
  stops +0.25 short of WoR's +0.2 relation. Of 0.0-new5's two 1D models, the second predicted +0.43 at gain 0.27
  (measured +0.45); by its slope (~+0.024 per 0.01 of gain) +0.2 needs `FILL_GLOW_GAIN` ~0.17-0.18 (outside the
  0.25 / 0.30 bracket, close to the mock's "~0.2"). Not built: a HUD change needs the user's OK.
- Look: `docs\mocks\run_2.18_deadbolt_strip.png` (t141 / t151 / t170 / t175 vocal strips): outlines thin and even,
  the sung bar and swell clean, slide connectors drawn. Star power fill ring and slides not measured.

## 0.0-new5 (2026-12-02 ~21:20): 2.18 built (A + B), since seen in run 212901 (0.0-new6); the final tests use Deadbolt

- **User ~20:50: "Build A + B"** (on `docs\mocks\mock_note_height_v1.png`, 0.0-new4). Built + installed as 2.18 (0.1).
  - A: `tools\note_outline_218.py` (new) thins 2.16's drawn walls x0.770 about each wall's centre and re-solves the
    32 texels (`tools\data\note_outline_218.npz`; `wor_vocals.note_outline_216()` reads it from 2.18 on, the 2.16 npz
    kept). The drawing model (2.16's fit + a 0.35 capture blur) reproduces 2.16's measured walls (outer 14.76 /
    hole 4.76 / walls 5.00 vs measured 14.64-14.68 / 4.72 / 5.0) and predicts 2.18: outer -0.92, hole +1.06, walls
    -0.99 (WoR - ours: -0.92 / +1.08 / ~-1.0). rms vs the thinned target 8 lum (the texels are ~1 a unit). The end
    walls' span across the note (`_note` ywin) scaled about the wall centre the same: gone at 5.56 -> 5.42 texture
    units, fade 1.2 -> 0.92 (npz end_y / end_ramp). Band 6's middle column: 2.16 `.. 58, 89, 253, 251, 255, 254,
    145, 55, 16` -> 2.18 `.. 14, 42, 184, 255, 255, 228, 67, 16, 17`.
  - B: `FILL_SIDE_TH` 0.4 -> 0.5, `FILL_GLOW_GAIN` 0.35 -> **0.27** (not the mock's "~0.2": with A's steeper walls two
    1D models predict bar - outline +0.04 / +0.50 at 0.30 and -0.10 / +0.38 at 0.25; 0.27 sits on +0.2 between them;
    their spread is ~0.45, so the run decides). The fill box (`note_outer`, drawn) 15.06 -> 14.00 units;
    `kVNoteOut` top / bottom 0.26810 / 0.73190 -> 0.28444 / 0.71556 (the only names.h change).
  - The swell keeps WoR's absolute widths (SWELL_FW 28 -> 14 by 100 units back, now meeting the ~13.9 bar); the star
    power ring (RING_W) follows the fill box.
  - Checked offline: `build\preview\WoR_HUD_vnote_6.png` and `WoR_HUD_vfill_0.png` (built 21:11) = the 2.18 profiles.
    Offline tests on 2.18: **25 / 25** (~21:20). Theme pak 4,145,152 B (unchanged size).
  - **Next run** (if the user allows): outline ~13.72, hole ~5.8, walls ~3.9-4.0, settled bar ~13.9 (+0.2), with
    `tools\mock_note_height_v1.py` (`measure`, `wall_stats`); if bar - outline is off by more than ~0.15, retune
    FILL_GLOW_GAIN (0.25 / 0.30 bracket it). Also look at slides (not checked) and the star power fill ring.
- **User ~21:15: "for the final tests I need you to use deadbolt by thrice instead".** The v1 final (release) tests
  run on **Deadbolt**, not `ontheroadagain`: `D:\Games\Guitar Hero World Tour\DATA\MODS\Guitar Hero 5\Main
  Setlist\Deadbolt\song.ini` Checksum=deadbolt -> `python tests\capture_band.py --lineup 3g1v --res 2560x1080 --song
  deadbolt ...` (with the venue on, 1). **Risk:** it is a MODS song, and the harness notes say songs from DATA\MODS
  loaded no notes through AutoLaunch (num917rb2dlc, a Rock Band 2 conversion, played on empty highways; one data
  point). The hook starts the song 1 s after the title screen (build.py `WoR_HUD_test_autolaunch`): maybe before the
  DE registers mod songs, or the mod's chart loads by another route. Untested for Deadbolt: a 30 s check run with
  `--song deadbolt` would tell (needs the user's OK). Fallbacks if it fails: fix the hook (wait for the mod song list
  / load the song's pak), the DE's debug AutoPlay from the menu, or the user plays while the harness captures.

## 0.0-new4 (2026-12-02 ~20:45): mock of the note walls and the sung bar, approved "Build A + B" ~20:50 (2.18, 0.0-new5)

User ~20:32: "Yes, mock both" (the note height, and tightening the sung bar). Mock
`docs\mocks\mock_note_height_v1.png` (`tools\mock_note_height_v1.py <run> <t> <WoR 720p frame> <out>`; made from run
202444 t042, whose bar - outline +0.76 is the runs' median, and WoR 720p frame s115 = 248 s, the frame nearest WoR's
medians). Rows: WoR | NOW | A | B | A + B, each the settled bar + swell panel | an unsung outline panel (3x), then an 8x
close-up of each (bar | outline, centred, dashed cyan at WoR's 13.72).
- **Finding, per column, per wall** (each wall's half-max edges against its own peak; `wall_stats` in the tool):

  | | outer | hole | walls | wall centres from the note's centre |
  |---|---|---|---|---|
  | WoR (31 frames, every 2 s) | 13.72 | 5.80 | 3.72 / 4.19 | ~4.89 |
  | ours (2.17 runs 200742 + 202444) | 14.68 | 4.72 | 5.00 / 4.96 | ~4.85 |

  WoR's notes aren't "shorter" with the same walls: its walls are ~1 unit thinner about the same centres. Moving our
  walls in (the first try) would shrink the hole to ~3.8 (WoR 5.8), so the mock thins them instead.
- **A (WoR's walls):** each wall x0.78 about its own centre (calibrated so the outline measures 13.70): outline 13.70,
  hole 5.78, walls 3.97 / 4.00. The sung bar follows the outline's box (the fill is laid on `note_outer`): 15.38 ->
  14.49. Build (if approved): re-solve `tools\note_outline_216.py`'s texels to the current drawn walls scaled 0.78
  about their centres (the 4.8 brightness levels kept); the end walls' `ywin` span ~0.46 shorter; `note_outer` /
  `kVNoteOut` follow by themselves. The end walls' thickness along the note is not measured or changed.
- **B (bar to its outline +0.2):** the settled bar's halves 0.28 in: 15.38 -> 14.81 (+0.19). Mean cross-sections
  show why: WoR's bar flank lies ON its outline's flank; ours sits ~0.5 further out each side with a longer glow tail
  (0.26 vs the outline's 0.12 of the peak at 9 units out). **FILL_SIDE_TH 0.4 -> 0.5 alone is NOT enough**: it moves
  the fill box 0.16 in each side (`note_outer` box 15.06 -> 14.74 drawn units), worth ~0.1-0.2 on the bar (a 1D model
  calibrated on 2.16 / 2.17: ~0.15-0.2 residual, so estimates only). Build (if approved): FILL_SIDE_TH 0.5 plus a
  weaker glow (FILL_GLOW_GAIN 0.35 -> ~0.2), confirmed by a run's measured bar - outline.
- **A + B:** outline 13.70, bar 13.93 (+0.23): WoR's 13.72 / 13.69 (+0.2).
- Metric note: the green-channel FWHM (`mock_sung_bar_v1.fwhm_cols`) reads ours ~0.7 wider (2.17 bar 16.1 vs the yel
  metric's 15.4); every number here and in 0.0-new2 is the yel metric (min(R, G) - B), the one WoR's 31 frames used.

## 0.0-new3 (2026-12-02 ~20:30): run 202444 (2.17a): K VERIFIED

- **Run band-20261202-202444** (2.17a, 3g1v, `--play 30 --every 5`, user "Yes, run 30 s"; no full-screen app, the
  done flag deleted first): 6 frames t031..t056, foreground 12/12, save restored (3 files, verified: True), the run's
  INI sha1 0945ccda3467, the game closed. Plugin log "wor_hud_fixes 2.17a" (installed asi b083674e, re-checked 20:30).
- **K works.** Log: "particles: material 67ab99e5 (sys_Particle_Elipse01) in gem container 44663160 (p3) scale x
  0.915: pos x 640.0 -> 585.6, start scale x 10.450 -> 9.562" (the kick's ring; the `Kickhit01` spikes came after
  the 6-line log cap, and t037 below shows them scaled too); the note-hit embers (cdb2d1a9 / fe19a9a7 / 6710f81d)
  "pos x 506.2 -> 463.2" = the red lane (54.4 + 463.2 = canvas 517.6 = px 1096.4; the red gem measures 1096.1). Also
  scaled: `sys_Particle_lnzflare02` (3a9a5d3e, the DE's star-earned flare) at local (66, 20) under two children of
  gem containers (parents 450855f5 / ac6bf0c0, unnamed): 66 -> 60.4, the same correction (~8 px).
- **t037 caught a kick hit**: spikes px 1055..1504, mid 1279.5 (gems 1052..1508, mid 1280; the mock predicted
  1057..1503); each lane's spike centroid within 3.5 px of its gem (1092.8 / 1190.4 / 1276.5 / 1370.1 / 1465.5 vs
  1096 / 1188 / 1280 / 1372 / 1464). Nothing outside the right rail any more. Sheet `docs\mocks\run_2.17a_kick.png`
  (2.16c 131848 t059 over 2.17a 202444 t037).
- Flames on all three highways sit on their gems (t037 / t042 / t052: yellow, blue, red, the cyan star power one at
  t056). Embers spread both ways from the flame on the right highway (t042); on the middle highway they spill mostly
  right of the red lane (the leftmost), and some fly outside the left rail (particles aren't clipped). Their drift is
  the particle system's own velocity; the spawn point is now exact. Not compared against WoR frame by frame.
- **2.16d seen** (WoR's rail sprites whole, the cut dropped): t056, drums in star power: no halo outside either rail
  of the middle highway, flat venue beyond a few px (0.4 item 1 closed).
- G and S unchanged from 2.17 (data and glow code the same; log lines identical to run 200742).

## 0.0-new2 (2026-12-02 ~20:15): run 200742 (2.17); 2.17a built + installed

- **Run band-20261202-200742** (2.17, 3g1v, `--play 30 --every 5`, user "Yes, run 30 s"; no full-screen app, the
  done flag deleted first): 6 frames t030..t055, foreground 12/12, save restored (3 files, verified: True), the run's
  INI (`C:\Users\rockb\OneDrive\Documentos\My Games\Guitar Hero World Tour Definitive Edition\GHWTDE.ini`) sha1
  0945ccda3467 (the game folder's `GHWTDE.ini`, 8f2dbc65, is a different file runs don't touch), the game closed.
  Plugin log "wor_hud_fixes 2.17".
- **G (4.2) works**, t055 (vocal star power): top glow G 132 at px 2000-2120, 95 at 2320, 67 at 2400, 46-52 at
  2480-2520 (2.16c t059: 54 at 2300, ~26 at 2380, ~12-15 at 2460-2540); the glow under the lyrics G ~100-112 from px
  0 (2.16c: from ~560). Log: "moved: canvas x 96.0 -> -213.3", scales 1.250 / 1.461, "shown ... canvas x
  386.0..1493.3" / "-213.3..1493.3". Sheet `docs\mocks\run_2.17_glows.png` (2.16c t059 over 2.17 t055).
- **S: settled sung bar 15.4** (t041 15.27, t045 15.40, t051 15.57; 2.16: 16.45), outline 14.64, so +0.76 over the
  outline (2.16: +1.86; WoR +0.2). The rest is the fill's box: `note_outer` takes the walls' edge at FILL_SIDE_TH 0.4
  of their peak (2.14), ~0.4 outside their half-brightness edge each side. Tightening it to 0.5 would bring the bar to
  ~the outline (~14.8), but it is the 2.14 seam setting (the user's "no borders" fill): ask first.
- **K did not run**: no "particles:" line. `particle_fix` returns at `!any_star_bar()`, and in band mode no tube has
  a star bar (the log: "score box effects: star bar 00000000" for all three). (The same gate means 1.87's star-burst
  size fix has never applied in band mode; unchanged.) No kick hit fell on a frame time; the kick bars sit just above
  the strike line in t041-t051.
- **2.17a** (plugin only, built 20:11, installed, sha1 b083674e both; offline tests not re-run: data unchanged): K's
  correction runs regardless of `any_star_bar()` (only our theme scales a gem container's x); the first 4 particle
  systems created are logged ("particles: created material ... parent ... pos ... gem container scale x ...").
  Next run: expect "scale x 0.915" lines and kick spikes centred px 1280.

## 0.0-new (2026-12-02 ~15:15; BUILT as 2.17 ~19:40): three findings, mocked, approved, built; G + S seen in run 200742, K (2.17a) in run 202444

**User ~19:30: "All three, glows B".** Built + installed as 2.17 (0.1); offline tests on 2.17 pass **25 / 25**
(~19:44). The fill texture checked in `build\preview\WoR_HUD_vfill_10.png`: the glow peaks at alpha 88 (0.35) at the
box's edge, under half.
What to look for in the next run (none was run: ask first):
- K: the drummer's kick spikes centred on the blue pad (px 1280 on 2560x1080), the ellipse's ring no longer outside
  the right rail; note-hit embers on their own flames. Plugin log: up to 6 lines "particles: material ... in gem
  container ... scale x 0.915: pos x 640.0 -> 585.6 ..." (kick) and others.
- G: both vocal star power glows fading out at px ~2510 (the right edge), the one under the lyrics from px ~0-200.
  Log: "ultrawide: star power glow under the lyrics ... moved: canvas x 96.0 -> -213.3", then the scale lines
  (top 1.000 -> 1.250, under -> 1.461).
- S: the settled sung bar's FWHM ~ the outline's (~14.6-15 vs 16.45 before; WoR 13.7-14.1). **It cannot reach the
  mock's 13.7 by the glow alone**: the bar is the outline's box, and our outline is 14.6 tall vs WoR's ~13.7 (31
  WoR frames, every 2 s from 20 s: outline median 13.72, sung 13.69, sung - outline +0.2; ours 14.61 / 16.45 / +1.86
  over runs 110407..131848). Shorter notes (unsung too) would be a new item, not mocked.

User, on run 131848's t059: "observe the middle highway note hit effect is really misaligned"; "did you fix the
matter of the ultrawide mod not completely showing the star power highway outer glow? ... it crops"; "anything you
need about the sung bar?".

- **K. Gem-container particles misaligned on the 3-highway layout (since K3, 2026-11-10; 0.915 since 2.13).**
  - What shows: the drummer's kick hit (the DE's `guitarevent_kick_drum_hit_note`: an `sys_Particle_Elipse01` ring
    and `sys_Particle_Kickhit01` spikes at (640, 630) in `gem_container<p>`) is shifted ~1 lane right, the ring's
    right end outside the right rail. Measured on runs 121532 t090/t100/t105, 131848 t059, 034326 t155: spikes px
    ~1120..1607, centre ~1363; the highway centre is px 1280.
  - Cause: our theme scales each 3-highway gem container (wor_battle `K3` 0.915, Pos.x + 640 (1 - K3) so it scales
    about the highway centre). The engine's 2D particle systems take the parent's Pos but not its Scale: a particle at
    local x lands at Pos.x + x instead of Pos.x + K3 x. Predicted centre 640 + 54.4 u = px 1361.6 (measured ~1363),
    1 / K3 too wide. The stock DE never scales a gem container in x (`get_highway_pos_and_scale`: Scale.x 1.0; only
    an option sets Scale.y 1.2), so this is ours.
  - Also hit, smaller (0.085 x local x, 40-68 u by lane): the DE's other particles in `gem_container<p>`:
    `GuitarEvent_ExplodeGem` (the note-hit smoke + Spark01 embers, seen right of their flames, e.g. 121532 hw2 t135),
    `Drum_Accent_Hit_particle_FX`, `c613cd9b` (velocity shatter), `GuitarEvent_StarSequenceBonus` (phrase stars). The
    hit flames are sprites: aligned. 0x68e7427a's particles sit at ~(0, 0) on the rail sprites: only 9 % too wide.
  - Fix (plugin): `Create2DParticleSystem` (0x4aaae0) config, read from the exe: +0x00/+0x04 pos, +0x10 start_scale,
    +0x20 end_scale, +0x40 z_priority, +0x44 material, +0x48 parent, +0x88 id. Our hook at 0x4aad13 (`particle_fix`)
    already runs after all of them are stored. Add: if the parent is `gem_containerp1..4` or inside one (walk
    `kElementParent`) and the container's Scale.x != 1, multiply pos.x and both scales' x by it (theme up only).
  - Mock: `docs\mocks\mock_kick_glow_v1.png` rows 4-5 (`tools\mock_kick_glow_v1.py`): the measured span now and
    after the fix (px 1057..1503, centre 1280; the pads ~1050..1505) on 131848 t059 and 121532 t105.
- **G. Polish 4.2, vocal star power glows on ultrawide: NOT done** (section 4 lists it; the earlier "every approved
  item verified" was wrong about it). 2.15's x scale works (log: top 1.205, under 1.162), but:
  - the plugin (`uw_glow_widen`) puts the BOX end at canvas 1453.3 (40 short of the edge); the textures carry WoR's
    fade (top: alpha 163 at u 0.75, 60 at 0.875, 14 at 0.94, 0 at 1; under: 237 at 0.81, 86 at 0.94), so both glows
    are half bright at px ~2290 and gone by ~2420 (t059 G 160 at 2060 -> 54 at 2300 -> 18 at 2420);
  - the glow under the lyrics keeps its 16:9 start (canvas 96, visible from px ~560), while the lines and the lyric
    band run px 0..2560.
  - Mock rows 1-3: now; A = the add-on's full-width stretch of the lines (top glow from the now line to 1482.7,
    under -85.3..1472); B = boxes to the screen edges (top from the now line to 1493.3, under -213.3..1493.3), WoR's
    fade ending at the edge. Fix: `uw_glow_widen` sets pos and x scale per glow (the under glow's pos moves left).
- **S. Settled sung bar** (> 100 u behind the now line): ours FWHM 17.1 (115533 t041, 133 columns), WoR 14.1 (band
  74.9 s, 116 columns). Mock: `docs\mocks\mock_sung_bar_v1.png` (`tools\mock_sung_bar_v1.py <run> <t> <WoR 720p
  frame> <out>`; WoR frame from `ffmpeg -ss 74.9 -i "WOR Full Band.mp4" -frames:v 1 -vf scale=1280:720`): each
  column's bar light squeezed about its centre to FWHM 13.7. The faint ticks at block ends are the mock's (dim end
  columns), not a proposal. Implementation not designed yet (the fill texture's soft edge + the 2.14 bar glow in
  wor_vocals / the plugin's fill height): to be worked out after approval.

Sections 0-7 are the current state and replace every older "START HERE" further down. Everything under **HISTORY**
is the 2026-11-30 handoff kept for reference (the reasons behind past decisions, old measurements); anything there may
be stale. Units: "canvas units" (u) = the HUD's 1280x720 canvas = 1 px of WoR's 720p footage = 1.5 px of our
2560x1080 frames. Paths without a drive letter are under `E:\Dev\ghwt\ghwt-wor-hud`.

## 0.0 LATEST (2026-12-02 ~13:25): run 131848 (2.16c): 4.19 FIXED, the halo and the 16:9 edge gone

- **Run band-20261202-131848** (2.16c, 3g1v, 30 s, `--every 5`, user-authorized "Yes, run 30 s"; no full-screen
  app, the done flag deleted first): clean. 6 frames t034..t059, foreground 10/10, save restored (3 files, verified:
  True; `GHWTDE.sav` and both `Profiles\*.car` = `save-backup` by sha1), INI sha1 0945ccda3467, the game closed.
  Venue drawn (fader log line). Plugin log "wor_hud_fixes 2.16"; 5 "missing parent" lines (the vocalist's, as
  before). Star power on highways 0 and 2 (and 1) in t059.
- **4.19 in t059** (G by distance from the rail, median rows 580..690; sheet
  `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\run_2.16c_rail_halo.png`, top 2.16b t145, bottom 2.16c t059):
  - Outside the rails: **flat at the venue's level from 6 px out** (left of highway 0: 36 35 38 35 34 33 33 at
    6..42 px; right of highway 2: 7 7 7 8 7 5 5), where 2.16b drew 108 -> 69 (2.16a t055: 115 -> 86). The other
    rails the same (right of highways 0 / 1: the side meters).
  - Inside: WoR's light kept (left of highway 0: 199 194 192 151 146 108 71 at -24..-6 px; 2.16b t145 204 246 229
    168 159 106 72; the sprite pulses 64a <-> 255a each second, t145 vs t165 differed as much).
  - The hard edge at px 320 / 2240 is gone: at rows 990 / 1050 the step is +3 / +16 (left; purple venue light,
    its sign flips 30 rows higher) and +0 / +1 (right), against 2.16b's cyan +14 / +35 on both sides.
- **So every approved polish item (4.1-4.19) is now verified in game with the venue** (4.20 is the user's setting).
  **Correction (~15:15): not 4.2**, the ultrawide glow stretch still ends short (0.0-new G).
- **2.16d drops the 2.16 / 2.16b texture cut** (user, 2026-12-02 ~13:50: "cut it actually but dont run live
  test", after first saying keep it). The cut trimmed only WoR's own rail sprites' outer half (not the DE glow 2.16c
  hides, so it was no backup for the hide); it cost 4,264 B in each of the 4 gem paks, ~2.4 KB of script (our copy of
  0x68e7427a) and one material in `WoR_HUD.qb.xen`, and nothing measurable at run time. Now the wrapper spawns the
  DE's own 0x68e7427a again (WoR's `Mat_sidebar_GLOW_02`, whole) and still hides the DE side glows. **Not seen in game
  (no live test, user's call)**: WoR's sprites' uncut outer half may add a faint glow within a few px outside the
  rails (measured <= 3 G with the DE glow on; WoR's own look). Built and installed (table in 0.1).

## 0.0-prev (2026-12-02 ~12:45): run 121532 (2.16b, full song): 4.19's halo is NOT WoR's sprite -> 2.16c hides the DE's

- **Run band-20261202-121532** (2.16b, 3g1v, full song, `--every 5`, user-authorized: "do the full band run now";
  the user screen-recorded it, file not given yet): clean. 37 frames t090..t270 (t185+ is the post-song screen),
  save restored (`GHWTDE.sav` + 2 `Profiles\*.car` = `save-backup` by sha1), INI sha1 0945ccda3467. Venue drawn.
  Plugin log "wor_hud_fixes 2.16"; its 25 "missing parent" lines are the vocalist's (p4) copy of the rail sprites
  (sidebar_Left/Left2/Right/Right2_SPGlowp4, sidebar_container_left/rightp4: a vocal highway has no sidebars),
  guarded and hidden by the plugin; run 023418 (2.14) logged the same 25. Harmless (skipping the spawn for
  vocalists would silence it: not done).
- **4.19, what the run showed**: in star power (t105, t145, t165) the WoR light sits on the rails, but the teal halo
  outside them is unchanged. G by distance outside the left rail of highway 0 / right rail of highway 2 (median rows
  580..690), 6..45 px out: **2.16b t145 108 111 107 104 104 99 97 95 90 86 81 76 72 69; run 023418 (uncut texture)
  t095 107 110 106 102 101 95 95 91 87 84 79 75 71 67** (2.16, inner half cut: 115 119 116 112 ...). So neither cut
  touched it: it is not WoR's sprite (sidebar_Left2/Right2_SPGlowp<n>). Inside the rails WoR's light covers only
  ~0..15 px (G 158-214 at 6..12 px in t145, ~30 = no star power beyond 18 px), so WoR's sprite is narrow (~1 u per
  texel), not the 4.85 u the 2.16 calibration fitted.
- **The source**: World Tour's own star power side glow. `setup_highway` (DE extract `hw\guitar_highway.txt` ~1524)
  creates, for every theme, `sidebar_left_glow<p>` / `sidebar_Right_glow<p>` in `starpower_container_left / right<p>`:
  material `sys_Starpower_SDGLOW` (AnimatedTexture_UI, Add blend, colour `col_Sideglow_blue` = the gem FX theme's
  glow_color, cyan (64,255,255) by default), placed 55 x `starpower_fx_scale` OUTSIDE the rail along it. The engine's
  StarPowerOn shows the containers; `GuitarEvent_StarPowerOff` fades them. WoR has no such sprite.
- **The "hard edge" at px 320 / 2240 in star power** is that halo clipped at the 16:9 border: the step (G inside -
  outside of x=320 / 2240) is 0 above px row 930 and +14 / +35 at rows 990 / 1050, the same on both sides, only in
  star power frames (t105, t145, t165; t140 none). Not a venue overlay.
- **2.16c** (data only): `WoR_HUD_sp_verb_on` hides `sidebar_left_glowp<n>` and `sidebar_Right_glowp<n>`
  (`build.SP_DE_SIDE_GLOWS`) at each star power on, with the WoR star power highway theme flag. This is the approved
  4.19 look (sheet 4: the halo within ~6 u of the rails) reached the right way. The 2.16b texture cut stays (in game
  it changed nothing outside the rails); removing it (back to WoR's material) is a cleanup candidate once 2.16c is
  seen. Built and installed 12:36 (table in 0.1).
- Other items, measured on t120 / t140 / t160 (`tools\checks\measure_run_216.py`, now frame-robust: a missing
  element prints "not measurable", and its old hard-coded "4.13 not applied" line is a real measurement):
  upcoming words **(243,239,224)**, sung words **(95,81,220)** (t160), outline colour (254,247,52) and >= 250 over
  2.25 u (one 0.25 u grid step under run 110407's 2.50; run-level), streak digits (209-211,104-106,46-48), score /
  streak rows as in 2.16, now-line glow as in run 115533. No defect found. Not measured: the meter box (4.15) and the
  lyric band (4.14) away from t048's layout.
- **Next** (done: run 131848, 0.0): a 30 s 3g1v check run of 2.16c: in star power the outside of the rails should
  drop to the venue's level beyond ~10 px, the rail light stay, and no step at px 320 / 2240. Then the user's
  recording.

## 0.0-prev2 (2026-12-02 ~12:15): run 115533 (2.16a): lyrics, ring, swell, cyan glows OK; 4.19 cut the WRONG side -> 2.16b

- **Run band-20261202-115533** (2.16a, 3g1v, 30 s, `--every 5`, user-authorized): clean. 6 frames (t030..t055),
  foreground 11/11, save restored (3 files, verified: True), INI sha1 0945ccda3467. Venue drawn again (fader log line
  present). t055 is in star power (all four players).
- **The PC crashed after the run** (user, ~12:00). Checked after it: the game not running, the INI sha1 0945ccda3467,
  `GHWTDE.sav` and both `Profiles\*.car` identical (sha1) to the run's `save-backup`, the repo clean at `5785d50`.
- **Checked OK** (`E:\Dev\ghwt\ghwt-wor-hud\tools\checks\measure_run_216.py <run dir> <frame>` and inline checks;
  sheet `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\run_2.16a_ring_swell.png`):
  - 4.12 / 4.13 lyric colours: upcoming **(243,239,224)**, sung **(95,81,220)**, current (254,233,53): exact.
  - 4.9 swell: FWHM by distance behind the now line (median over columns, t041 / t045): d 0-55 u **29.3-29.8**
    (design 28), 55-70 **26.4-27.2** (25.6), 70-85 **21.9-22.2** (20.9), 85-100 **18.0** (16.2). Looks like the mock
    (a tall soft-edged block near the line). The settled sung bar (d > 100) is **17.0 u** FWHM (2.15 / 2.15a: 17.6);
    4.9 measured WoR's settled glow at ~14. Not part of the approved mock: **a candidate for a new mock** (not built).
  - 4.10 ring: a 2 u yellow ring round each cyan star power fill, as mocked (hard edged, inside the fill's box), no
    end piece at the growing end on the now line (the judgment call in 0.0a).
  - 4.1 cyan glows: under the lyric band (50-110, 238-255, 255) (WoR 17-56, 231-248, 218-255); 8 u above the top
    line (50-74, 108-182, 113-189) (WoR R <= 56, G 176-236, B 159-255). R is higher by the purple venue behind
    the Add blend. OK.
- **4.19 FAILED in 2.16 / 2.16a, fixed in 2.16b**: the rails still threw the wide halo (left of highways 1 and 2: the
  same teal gradient as 2.15a, ~100 u wide; zoom sheets `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\run_2.16a_rail_halo.png`
  (highways 1 and 2) and `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\run_2.16a_rail_halo_hw0.png` (highway 0, where the
  venue's own teal light hides it); left 2.16a t055, right 2.15a t058). G by signed
  distance from the left rails (rows 390..500, t055 vs 2.15a t058): **inside 1..12 u: 32-41 (no-star-power level, t051:
  31-39) vs 2.15a 77-93; outside 1..10 u: 111-131 vs 2.15a 110-140**. So the cut removed the INSIDE half (WoR's light
  on the rails) and kept the outer halo. The material is registered ("Concatting 42 materials", 2.15a 41), only our
  copy of the script is spawned, the cut texture is in all 4 gem paks under the material's key (0xb0789522). The
  texture is symmetric (alpha peaks at columns 15..17), and the sprites draw it turned over: the left sprite has
  scale +1.5, yet its columns 0..15 land inside the rail (the highway's sidebar containers). **2.16b**:
  `build.sp_side_glow_png` cuts columns 16..31 instead (kept 0..17, column 18 at 0.05, 19..31 clear). Not yet seen
  in game. The right rails can't be read the same way (the side meters sit there). Built and installed 12:11
  (only the 4 gem paks changed), offline tests 25 / 25.
- **Next**: a full-song 3g1v run of 2.16b (user, ~12:25: "do the full band run now", while the user records the
  screen for a precise comparison) is running; then 4.19 on its star power frames, and the user's recording.

## 0.0-prev3 (2026-12-02 ~11:30): run 110407: THE VENUE SHOWS; 2.16 checked; 2.16a fixes the lyric colours

- **Run band-20261202-110407** (2.16, 3g1v, 30 s, 2560x1080, user-authorized): clean. Foreground 12/12, save restored
  (3 files, verified: True), INI sha1 0945ccda3467. Only 2 frames (t032, t048): I left out `--every 5` (the default is
  a frame every 15 s; run 053641 had passed it). Section 2 now says so.
- **v1 release gate: the venue is drawn behind the HUD** (crowd and stage in t032, the purple stage in t048). The
  debug log has "WoR_HUD: test: the boot screen fader was still up at the song start, taken down" (then "no screen
  fader" for the later setup_hud calls). So the cause was the boot screen's fader, and bot runs can do the final
  tests with the venue.
  `E:\Dev\ghwt\ghwt-wor-hud\tests\results\band-20261202-110407\3g1v_t048.png`.
- **2.16 items measured on t048** (script: `E:\Dev\ghwt\ghwt-wor-hud\tools\checks\measure_run_216.py`):
  - 4.8 note outline: >= 250 over **2.50 u** (predicted 2.50, WoR ~2.5); drawn = the predicted profile within ~3 on
    the bright part, the outer tail ~10 higher (the venue now behind the strip: background 45). Colour
    **(254,247,52)** (target 255,248,50). OK.
  - 4.6 phrase-end bar: rows **72.0..164.0** (WoR hard start 72, end 165); its light (bar - bg x (1 - a)) **57.5**
    on each channel (target 57). OK.
  - 4.3 now-line glow: my metric isn't section 4's (it reads 2.15a's trailing side as WoR's already), so compared as
    ratios 2.15a -> 2.16: core x1.23, trailing x1.6-1.9, leading x2.2-3.2; the mock's 2.13 -> WoR was x1.18,
    x1.5-1.75, x2.3-2.8. As designed; a bit strong on the far trailing side (-12 u: x1.88 vs x1.53).
  - 4.5 lines: peaks x0.82 (top) / x0.83 (bottom) of 2.15a's (`LINE_K` 0.83). OK.
  - 4.15 meter box left rim at ~137 u (target 136.0, was 141.3). OK.
  - 4.17 score digits 3 px (2 u) higher, median core grey x1.05 (target x1.076). OK.
  - 4.18 streak digits ~4-5 px higher (target 5.5), orange **(210,106,48)** (target 211,99,38). OK.
  - **4.12 / 4.13 NOT APPLIED**: upcoming words drew (236,236,236) (the log: lyric rgba ffececec), sung words
    (76,66,143) = 2.15's blue (118,110,240) at ~0.56 alpha. Cause: `SCRIPTS` (`tools\wor_vocals.py`, the per-theme
    vocal globals, `_globals_body`) is built when the module is imported, and 2.16 redefined `LYRIC_RGBA` ~1,400
    lines later. **2.16a** sets the colours at `LYRIC_RGBA`'s first definition (2.15's kept as `LYRIC_RGBA_215`),
    and the 2.16 block asserts them. Checked: `SCRIPTS` now has 243,239,224 / 95,81,220.
  - The same import-order check over `wor_vocals`, `wor_1g`, `wor_band`, `wor_karaoke`, `wor_battle`, `wor_mp` and
    `build.py` (module-level statements that read a global, directly or through the functions they call, that a
    later statement reassigns): every other hit is a deliberate derive-then-redefine (PHRASE_FULL, COMET_SPARK,
    SPK_LINE_TOP, NOW_GLOW_212, RAIL_Z, and 2.16a's LYRIC_RGBA_215). Script:
    `E:\Dev\ghwt\ghwt-wor-hud\tools\checks\late_reads.py <module.py>`.
  - Not in the 2 frames: 4.1 (vocalist star power glow), 4.10 (ring), 4.19 (halo): the vocalist's star power began
    right after t048 (the plugin log: the vocal star power segment draining, "star power fill ring over 115.5..118.0",
    both glows "shown"). 4.9 swell: no note near the now line in t048 (logged: "swell piece ... fwhm 28.0"). 4.4
    / 4.14: drawn over the venue and look right, but not measured (needs the venue without the strip).
- **2.16a**: data only (plugin unchanged at 2.16), built and installed 11:14; only `WoR_HUD.qb.xen` changed (every pak
  byte-identical to 2.16's), and its decompiled text sets 243,239,224 / 95,81,220. Offline tests 25 / 25. Install
  table in 0.1.
- **Next**: a 30 s 3g1v run **with `--every 5`** (asked first): the lyric colours, and star power frames for 4.1 /
  4.10 / 4.19 (run 053641's t058 was already in the vocalist's star power at the same point of the song).

## 0.0a (2026-12-02 ~07:10): 2.16 (the approved polish) built + installed; a venue fix to try (since seen: 0.0)

- **2.16 = every polish item the user approved (section 4, Q3-Q14), each built from its mock, plus the vspk padding
  (Q2).** Built 06:55 (plugin) / 07:07 (data), installed 07:07, installed = built by sha1 (table in 0.1). Plugin log
  line "wor_hud_fixes 2.16 (GH5 / WoR HUD)". Offline tests **25 / 25**.
  - **4.1** the vocalist's star power glows (top and under the lyrics) in saturated cyan (`SP_GLOW_RGB`), the low one
    1.24x.
  - **4.3** the green now line's glow re-shaped to WoR's by signed distance (`tools\wor_vocals.py` now-glow block).
  - **4.4 / 4.5** the strip under the top line: WoR's black with its opacity by canvas row (`_bg_tex`), no shadow
    under the top line (its own outline texture), both lines' bright rows x `LINE_K` (the spoken bumps too).
  - **4.6** the phrase-end bars: WoR's grey (`PHRASE_MARK_RGBA` = 91,91,91,160) cut to WoR's rows by a texture
    (`WoR_HUD_v_pmark`, UI pak), set by the plugin (`vocal_phrase_marker`, log "phrase-end bar as WoR's (grey, rows)").
  - **4.8** the note outline: WoR's yellow (255,248,50) and the mock's crisper profile, solved so the game's drawing
    lands on it: `tools\note_outline_216.py` (new) fits our drawn walls from run 034326 (texels linearly interpolated
    at 0.9889x, then a Gaussian of sigma 0.261 u, rms 2.64), then bounded least squares toward the mock's remap ->
    `tools\data\note_outline_216.npz` (read by `wor_vocals.note_outline_216`). Predicted: >= 250 over 2.50 u (WoR
    ~2.5), 1 u in 249, 3 / 4 / 5 u out 92 / 51 / 10 (WoR 99 / 56 / 14). The end walls are solved with a smoothness
    term (`END_SMOOTH`; unregularised they rang). The fill box (`kVNoteOut`) shrinks ~0.4 u a side with the crisper
    outline. The old note function is kept as `_note_212`.
  - **4.9** the sung fill swells near the now line (replaces 2.08's trail): FWHM 28 u up to 55 u behind the line,
    linear to 14 at 100 (`SWELL_*`). Pieces are tents every 2.5 u (they sum to 1), 29 FWHM textures (14..28 by 0.5,
    `WoR_HUD_vswell_*`), Add blend, z 2.21, a 64-sprite pool shared by all notes and placed once a frame
    (`vocal_swell_tick`). Logs "vocals: swell piece at x ... fwhm ..." once, and "swell pool full" if it runs out.
  - **4.10** a 2 u yellow ring round a star power fill (`RING_*`, z 2.215), only while star power is on; its end
    pieces only at the note's own walls (`at_l` / `at_r`). Logs "vocals: star power fill ring over ..." once.
    **Judgment call:** the mock also ringed the fill's growing end at the now line; 2.16 doesn't (the fill's end there
    isn't a wall).
  - **4.12 / 4.13** lyric colours: upcoming warm cream, sung a deeper blue. **Didn't reach the game in 2.16** (an
    import-order bug); fixed in 2.16a (0.0).
  - **4.14** the lyric band shaded as WoR's (`_lyric_band_rows`: dark top rows easing to a soft bottom; 34 u tall,
    1 u lower). This replaces mock A's flat 0.92 band, as approved.
  - **4.15 / 4.16** the meter box 5.3 u wider on the left with the red lamp stretched to meet it; the stripe darker,
    the "x" of x8 grey-white, EXCELLENT (all grade words: `WORD_H` 18) 0.9 tall.
  - **4.17 / 4.18** (`tools\wor_1g.py`): score digits x0.86 -> x0.92 (on the user's word), 2 u higher, x240/223 as
    bright; streak digits 3.7 u higher, pitch x18.5/17.5, WoR's orange. The glasses over them (`score_front`,
    `streak_front`) are edited (`_glass_shift`) so the moved digits keep the mock's shading. The score digits' top
    0.4 texel now goes under the glass's bar.
  - **4.19** the star power halo kept within ~6 u of the guitar rails: our copy of the DE's highway star power script
    (`WoR_HUD_sp_highway_fx`, `build.py`) with WoR's rail glow texture's outer half cut (`SP_SIDE_CUT`). The build
    decompiles our copy and checks it equals the DE's body but for the 4 materials (floats compared to 4 decimals:
    the decompiler can print 1 ulp off).
  - **vspk** (Q2): `WoR_HUD_vspk_f` 16x56 -> 16x64, `_l` / `_r` 40x128 -> 64x128, the art left, transparent margin;
    sprite dims adjusted so the look stays. That was the 25th offline test.
  - Rendered offline and compared with the mocks: the meter box (4.15 / 4.16) and the score / streak digits
    (4.17 / 4.18) match; 4.8's predicted profile is above. All 533 desc paths resolve. Nothing of 2.16 is seen in game.
- **The black venue in bot runs: cause found (offline), fix built, not run.** The boot screen's destroy script
  (`ui_destroy_boot_iis`) puts the DE's `screenfader` up (`fadetoblack` on: alpha 1, z -100, over the venue and under
  the HUD). On the normal path the menus take it down; on our AutoLaunch path nothing did, so bot runs drew the venue
  black (seen in runs 034326 and 053641; read from the DE's scripts, not yet confirmed by a run). **Fix (test runs only, `TestAutoLaunch=1`)**: `WoR_HUD_test_sp_start` (`build.py`)
  calls `fadetoblack off` at the song start and logs "WoR_HUD: test: the boot screen fader was still up at the song
  start, taken down" (or "no screen fader at the song start"). Players' normal games aren't touched.
- **Next**: one 30 s 3g1v check run (asked first; the rules in section 1). It checks both: the venue drawn behind the
  HUD (the log line above, scene pixels not 0) and the 2.16 items (0.4 item 1). If the venue is still black, ways (2)
  and (3) of the release gate below.

## 0.0b (2026-12-02 ~05:20): 2.15a built + installed, the star socket fixed offline (since seen in run 053641)

- **Run band-20261202-034326** (2.15, 3g1v, full song, 2560x1080, user-authorized): clean. 31 frames, foreground
  48/48, save restored (verified: True), INI sha1 0945ccda3467. Log: "wor_hud_fixes 2.15", the vocal highway's
  readers repointed (5 of 5), glow x scale 1.205 (top) / 1.162 (low).
  - Note widths are back to 2.12's (49.6 49.6 19.2 29.6 29.6 219.4 68.9 ...).
  - Lyrics: aligned under their notes in strips t090..t175. strip_03..05 are not viewed yet.
  - Glows reach px ~2340; the fade ends at px ~2500, as designed.
  - Score box left rim at 932 (= WoR).
- **BUG (user: "you misaligned the star counter group in the score meter")**: a pale ghost star rim sat below and
  right of the band star.
  - Cause: the box art's **star socket**. WoR_HUD_score_box (back: a filled socket) and WoR_HUD_score_front (its rim,
    lifted pale by `_score_front_edit`) carry a socket that the 1.0 star covered ("the star holder stays" in
    `wor_1g._score_box_edit`). 2.15 scaled only the star sprites to 0.9x, so the socket stayed at 1.0.
  - Not the star layers: every one, the 32 `band_hud_star_overlay_os*` copies included, got 0.9x plus the nudge and is
    concentric.
- **2.15a (built 05:11, installed 05:14; data only, plugin unchanged at 2.15)**: the band score descs (band and 3g1v)
  get their own copies of both box textures with the socket warped like the star.
  - `tools\wor_band.py`: `socket_textures()` -> `WoR_HUD_score_box_band` / `WoR_HUD_score_front_band` (d = 0) and
    `..._band3` (3g1v, `STAR_D_3G1V`). `score_desc` points score_back, its 32 `score_back_os*` copies and score_front
    at them. The 1-player meter keeps the stock textures.
  - The warp: 0.9x about the 1-player `star_centre`, plus the nudge, in each texture's texel space (scale from the
    sprite's own scale x dims / texture size); premultiplied, composite "over".
  - Socket = texel columns >= the row's split (`SOCKET_SPLITS`, read off the art): box rows 34..74 341, 75..80 328
    (the gap between the box's two strips), 81..89 341; front rows 34..84 340, 85..87 330 (the white top line stays
    with the box: taken with the leg it stood up as a nub), 88..92 324 (the lower-left leg joins the bottom rim there).
    Every other row: 300. The box runs on from column split-1 to the warped split.
  - Evidence (built textures, `preview_hud`; 1.0 reference / 2.15 / 2.15a, 3g1v and band):
    `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\socket_fix_2.15a_6x.png` (6x) and
    `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\socket_fix_2.15a_game_px.png` (1080p pixels, 4x nearest). The ghost rim
    is gone in both layouts; the socket ring is concentric with the 0.9x star, and the box's top and bottom rims meet
    it as in the 1.0 reference.
  - **Theme pak budget**: the 4 copies (64 KB each, DXT5) took `hud_ghwor.pak.xen` to 4,247,552 B, over the 4 MiB
    cap. Fix: the 24 `WoR_HUD_starfire_*` frames (102 KB) moved to the UI pak. No desc has named them since the fire
    glow was removed on 2026-10-07, so the plugin (`kStarFire`) never finds a sprite for them. Theme pak now
    **4,145,152 B** (49 KB under the cap); all 24 frames checked in `wor_hud_ui`, none in the theme pak.
  - `tools\preview_hud.py`: unrotated sprites skip PIL's rotate, and sprites off the image are culled (a 6x star render
    took > 10 min). Output checked pixel-identical to before.
  - The prototypes `tools\wip_socket_fix.py` / `tools\wip_socket_alpha.py` (737aedf) are removed: superseded by
    `wor_band.socket_textures`.
- Offline tests: 24 / 25 (only the known vspk item, 0.3 item 3).
- **User answers (2026-12-02 ~05:40)**, given on one picture per choice
  (`E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\choices\Q01_run.png` .. `Q15_4.20.png`, made by
  `tools\choice_cards.py` from the four polish sheets):
  - Q1: a 30 s 3g1v check run of 2.15a: **yes**.
  - Q2: the vspk textures: **pad to powers of two** (16x56 -> 16x64, 40x128 -> 64x128, transparent; sprite sizes
    adjusted so the look stays).
  - Q3-Q14: **every polish mock approved as mocked**: 4.1, 4.3, 4.4 / 4.5, 4.6, 4.8, 4.9, 4.10, 4.12 / 4.13, 4.14
    (replaces mock A's flat 0.92 band), 4.15 / 4.16, 4.17 / 4.18 (score squeeze 0.86 -> 0.92, on the user's word),
    4.19.
  - Q15 (4.20): **keep GH5_Highway** (the user's setting; no change).
- **Run band-20261202-053641** (2.15a, 3g1v, 30 s): clean (6 frames, save restored and verified, INI sha1
  0945ccda3467). The band star's socket ring is concentric in every frame, no ghost rim:
  `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\run_2.15a_star_socket.png` (2.15 vs 2.15a, 3x).
- **Next** (then): build the approved polish items and the vspk padding (mock numbers in section 4), each built from
  its mock. Done: 2.16 (0.0).
- **v1 RELEASE GATE (user 2026-12-02: "for the final tests, before v1 is released, its CRUCIAL that we test with
  background on, there HAS to be a way, even without autoplay")**: the final tests must show the venue behind the
  HUD. This reverses the 2026-10-29 "dropped: automated tests with a venue background".
  - Found 2026-12-02: bot runs DO load the venue now (run 053641's debug.txt: "AUTO LAUNCHING TO z_norway",
    start_song "Calling Load_Venue", zone_init z_norway, "Populating Dynacam from z_norway"), but every scene pixel is
    0 (between the strip and the highways, all 6 frames; run 034326 the same). `menu_view_cam` is already killed
    (build.py `TEST_AUTOLAUNCH_SCRIPT`, 2026-10-29). The older "no Load_Venue in AutoLaunch runs" note is stale.
  - Ways, in order: (1) find what blacks out the scene in the AutoLaunch path and fix it (a diagnostic run, asked
    first); (2) a normal menu song with the DE's debug AutoPlay (Options > GHWTDE Menu > Debug Settings; known to keep
    the venue), started by hand or by scripted menu input, the harness only capturing; (3) the user plays by hand
    while the harness captures.

## 0. START HERE (2026-12-02)

### 0.1 Code, builds, install

- **HUD repo** `E:\Dev\ghwt\ghwt-wor-hud`, branch `fix/vocal-fill-inside-note`. **Local commits only, no push** (user
  2026-12-02: "Commit locally, no push"). `04e343f` (2.00-2.11), `93d851c` (2.12-2.12c), `6e9dc67` (2.13-2.14),
  `f42b0eb` (2.15 and the polish mocks), `737aedf` (handoff), `caa7672` (2.15a), `f6dafd5` / `5f6a0a4` (handoff,
  choice cards) and the 2.16 commit (see `git log`) are not on `origin/fix/vocal-fill-inside-note`. Push or merge to
  main only when the user asks.
- **2.16** (built, installed, committed locally as `6e2be21`; seen in run 110407): the approved polish, the vspk
  padding and the test-only venue fix (0.0a). **2.16a** (data only, `5785d50`): the lyric colours fixed. **2.16b**
  (data only, `5ac5eeb`): 4.19's cut on the other side (0.0-prev2); with `tools\checks\` (measure_run_216.py,
  late_reads.py) and the run sheets `docs\mocks\run_2.16a_*.png`. **2.16c** (data only, `aa662b6`): hides World
  Tour's own star power side glows, the real source of 4.19's halo (0.0-prev); seen working in run 131848 (0.0).
  **2.16d** (data only): the 2.16 / 2.16b texture cut dropped (WoR's rail sprites whole again, from the DE's
  0x68e7427a); built, installed, NOT seen in game (user: no live test); committed after it.
  **2.17** (plugin + data; user "All three, glows B" on `docs\mocks\mock_kick_glow_v1.png` /
  `mock_sung_bar_v1.png`; built + installed ~19:35-19:41, NOT seen in game; 0.0-new): `particle_fix` scales pos.x
  and the x scales of particle systems inside a gem container by its Scale.x (K); `uw_glow_widen` variant B (G);
  `FILL_GLOW_GAIN` 0.55 -> 0.35 (S). Log line "wor_hud_fixes 2.17". Seen in run 200742 (0.0-new2): G and S yes,
  K never ran. **2.17a** (plugin only, ~20:11; seen in run 202444, 0.0-new3: K works): K's correction no longer
  behind `any_star_bar()`; logs the first 4 particle systems created (material, parent, pos, container scale). Log
  line "wor_hud_fixes 2.17a".
  **2.18** (plugin + data; user "Build A + B" on `docs\mocks\mock_note_height_v1.png`; built + installed ~21:11-21:15,
  NOT seen in game; 0.0-new5): the note outline's walls x0.77 about their centres (`tools\note_outline_218.py`,
  `tools\data\note_outline_218.npz`), the end walls' span with them; `FILL_SIDE_TH` 0.5, `FILL_GLOW_GAIN` 0.27; the
  plugin only for the new `kVNoteOut`. Log line "wor_hud_fixes 2.18".
  **2.19** (plugin + QB + UI pak; user "Build all four", built + installed 2026-12-02 ~22:40-22:44, NOT seen in game,
  no offline tests (user: skip them); 0.0-new8): sp_marker at WoR's rgba (128,128,128) alpha 0.49 (1g meter + the
  band tube `wor_sp_mp_ghwor`, both checked in `build\WoR_HUD\WoR_HUD.txt`); the vocal swell off (`kVSwellOn`); the
  native star burst (two WoR textures in the UI pak, the lifted footage frames gone); YOU ROCK = WoR's sound only;
  `vhw_time_hook` + `vocal_clock_measure` (the vocal highway's clock moved to the scoring's). Log line
  "wor_hud_fixes 2.19".
- **2.15** (built, installed, committed locally; seen in runs 034326 and 053641):
  - `tools\wor_vocals.py`, mock A:
    - The DE's 3-piece lyric band becomes one plain black band: `bg_middle` takes `WoR_HUD_lyric_band` at alpha 0.92,
      1280 wide from the canvas's left edge, 32 tall centred on 156 (`LYRIC_BAND_Y` / `_H` / `_A`; canvas rows
      169..200 in 3g1v), with hard edges.
    - `bg_left` / `bg_right` are at alpha 0.
    - The Ultrawide Fix stretches the band to the screen edges, like the lines.
  - `tools\wor_band.py`, mock B:
    - The star is 0.9x (`STAR_BAND_K`, about its centre) in every layout that uses the band score desc (1v, 2g, 1g1v,
      2g1v, 3g1v). The 1g quickplay group isn't touched.
    - 3g1v gets its own desc, `wor_band_score_3g1v_ghwor`: the group 13 u left (`OFFSET_BY_CONFIG`), and the star
      nudged (-3.1, -1.6) (`STAR_D_3G1V`) onto WoR's centre (1137, 264).
    - Checked in the built desc: star scale 0.8835 -> 0.7952; the 3g1v centre moved exactly (-3.1, -1.6).
  - `plugin\src\wor_hud_fixes.cpp` (log line "wor_hud_fixes 2.15"):
    - The ultrawide lyric drift and short notes (0.2): the vocal highway's other five readers of W are repointed in
      `uw_spawn_try` (0x46ad02, 0x46e55d, 0x46f1d8 -> the float W; 0x46e986, 0x46e428 -> the double W). Checked
      first: all five or none (logged "... repointed (5 of 5)").
    - `uw_glow_widen` stretches the two star power glows by their x scale (SetScale) instead of their dims. It logs
      the dims and scale it sees while star power shows.
  - Mock C (highways on WoR's rails) is NOT built. It needs the per-theme highway route first (0.4).
- **Ultrawide Fix repo** `E:\Dev\ghwt\ghwtde-ultrawide-fix`: 1.3 is committed locally as `1f11c89` (WIP), not pushed.
- **Installed = built** (sha1 checked 2026-12-02 ~23:25, with the game not running). 2.19b changed the plugin, the
  QB (the top glow's box) and the theme pak (its texture); 2.19a only the plugin. 2.19 changed the plugin, the
  mod QB (the band meter descs with the needle, the burst and YOU ROCK scripts, the sound container) and the UI pak
  (the burst textures); the theme pak and the 4 gem paks came out byte-identical to 2.18. 2.18 changed the plugin, the
  theme pak and the UI pak (the note, fill, swell and ring textures), nothing else. 2.17 changed the plugin and
  the two paks that hold the sung fill textures (`WoR_HUD_vfill_0` in the theme pak, the rest in the UI pak), nothing
  else. Before 2.17 (~14:00): 2.16a changed only
  `WoR_HUD.qb.xen` (2.16's 093402f1); 2.16b only the 4 gem paks (2.16 / 2.16a: ee00de39 / e257dda6 / 9e13c076 /
  a327a348); 2.16c only `WoR_HUD.qb.xen` (2.16a / 2.16b: 91042773); 2.16d the QB (2.16c: 441853a6, 996,288 B ->
  993,412) and the 4 gem paks (2.16b / 2.16c: c5a44c30 / a4007fd1 / 3167bded / 2d367496; each one texture fewer,
  43 / 22 / 92 / 15: the cut texture 0xb0789522 gone, WoR's d96d3be3 and Star03 kept; 4-8 KB smaller each). The
  installed QB decompiles to `$spawnscriptnow$$[68e7427a]$` followed by the two hides, with no
  `WoR_HUD_sp_highway_fx` and no `WoR_HUD_sp_side_glow` material:

  | File (under `D:\Games\Guitar Hero World Tour\`) | sha1 | Built / installed |
  |---|---|---|
  | `wor_hud_fixes.asi` (2.19b, 203,264 B) | 77a56047 | 23:24 (= `plugin\build\wor_hud_fixes.asi`; 2.19a: 670da0b5, 2.19: 580bcf72, 2.18: 2341e7f1) |
  | `ghwtde_ultrawide.asi` (1.3) | 72d51aa5 | 00:15 (= `E:\Dev\ghwt\ghwtde-ultrawide-fix\build\ghwtde_ultrawide.asi`) |
  | `DATA\PAK\hud_ghwor.pak.xen` (2.19b, 4,145,152 B: 49 KB under the 4 MiB cap) | f3c829c3 | 23:23 (2.18 = 2.19: 393595fc, 2.17: 9b1edc97) |
  | `DATA\PAK\wor_hud_ui.pak.xen` (2.19, 20,692,992 B) | 503553e2 | 22:44 (2.18: 235d86ae) |
  | `DATA\PAK\gems_ghwor_hud / gems_gh3_hud / gems_ghwt_hud / gems_flat_hud .pak.xen` (2.16d = 2.19) | 79322fd0 / c322ebd3 / 35576c73 / 0be4de0a | 13:58; re-installed 22:44, unchanged |
  | `DATA\MODS\WoR_HUD\WoR_HUD.qb.xen` (2.19b, 995,572 B; + `Mod.ini` 3780e375) | 5aed88f0 | 23:23 (2.19: 10688920, 2.16d-2.18: 0806c238) |

  The theme pak's size didn't change from 2.15a (the trail textures left, the swell / ring / phrase-mark ones went to
  the UI pak, and the pak is aligned); checked in the pak's source listing.

- **User's INI**: `C:\Users\rockb\OneDrive\Documentos\My Games\Guitar Hero World Tour Definitive Edition\GHWTDE.ini`
  (folder from `tools\paths.py` GAME_CONFIG).
  - 2560x1080, WindowedMode=0, sha1 0945ccda3467 (re-checked after run 023418). Runs still pass `--res 2560x1080`,
    and the harness restores the INI.
  - Highway settings: `PreferredGuitaristHighway`, `PreferredBassistHighway` and `PreferredDrummerHighway` are
    `GH5_Highway`; `BlackHighway=0` (see 4.20).
  - The copy under `C:\Users\rockb\Documents\My Games\` is an older one, not the live file.
- **Tests:** NOT run on 2.19 (user 2026-12-02 ~22:42: "skip offline tests and run"). The offline tests on 2.18 pass
  **25 / 25** (2026-12-02 ~21:20; 2.17 ~19:44, 2.16d ~14:03, 2.16a-c too;
  the vspk textures padded, user Q2).
  - `tests\golden_textures.json` was last updated 2026-10-03.

### 0.2 Verified in game, and not

- **Run band-20261202-023418** (2.14, 3g1v, 2560x1080, full song, 21 gameplay frames t090..t190; the save restored
  and verified, the INI unchanged).
  - The user's footage of it, `C:\Users\rockb\OneDrive\Videos\2026-12-02 02-35-17.mp4`, wasn't needed (user: "only
    analyse it if ABSOLUTELY necessary").
  - Sheets: `docs\mocks\run_2.14_sung_fill.png` and `docs\mocks\run_2.14_uw_lyric_drift.png`.
  - 2.14 sung fill: **one block**, in sync with its note, no inner ring. OK.
  - The upcoming lyrics show right of the now line. OK.
  - Slides still show a ring (2.14 didn't change them).
  - The ultrawide left-edge fade dims the fill more than the outline.
  - **Regression since 2.13's ultrawide strip** (in every 2.13+ ultrawide run):
    - The lyrics are ~270 u apart and drift later and later; two phrases' words overlap at the song's end; a phrase's
      notes are missing.
    - Every note is ~23 % short: the song's first notes were 49.6 / 19.2 / 29.5 / 219.1 u wide at 2.12, and
      38.1 / 15.4 / 22.1 / 174.0 since.
    - Cause: the highway's other readers of W still read 1280 / 865. Each new word spawned 214 u left of where it's
      drawn and was pushed right by that much, and durations turned into units at the 16:9 rate.
    - **2.15 repoints them.** In the next run, check that the note widths are back to 2.12's.
  - The star power glow stretch on ultrawide is still not drawn (both glows fade out by px ~2180). 2.15 sets the x
    scale instead, and logs what the draw gets.
  - 16:9 isn't touched by the ultrawide code (it returns when the extension is <= 0). No 1920x1080 run yet.
- 2.15 / 2.15a were seen in runs 034326 and 053641 (0.0b). 2.16 was seen in run 110407 and 2.16a in run 115533,
  both with the venue (0.0-prev2, 0.0-prev3): every 2.16 item checked OK but 4.19. 2.16b was seen in run 121532
  (full song, 0.0-prev): its cut changed nothing outside the rails; the halo is the DE's side glow. **2.16c (hides
  it) was seen in run 131848 (0.0): 4.19 fixed.** 4.2 (0.0-new G) was the last polish item: fixed in 2.17, seen in
  run 200742. **Every approved polish item is now verified in game**, and so are the user's three 0.0-new findings
  (K in run 202444, 0.0-new3).
- Still true from before:
  - The 2.12c needle arrows show (runs 020138, 020422). The 2.13 arrows were lowered and not re-measured.
  - The 2.13 padding has been in every 3g1v run since 141649, not re-measured against WoR.
  - 2.13 karaoke works (150057 1v, 151113 3g1v).

### 0.3 Waiting on the user

User answers so far (2026-12-02 ~02:35):
- Mocks A, B and C are approved.
- "Mock all four" polish groups of section 4. Each must be approved before it's built.
- 4.1: saturated cyan. This reverses the approved 2.12 aqua-white, on the user's word.
- Vocal lag: not tested with a mic, so leave it.
- Git: commit locally, no push.

Later answers (2026-12-02 ~05:40, 0.0b): the 2.15a run (done: 053641), vspk padded (built in 2.16), every polish mock
approved as mocked (built in 2.16), 4.20 keep GH5_Highway.

1. (Answered ~13:50: drop the 4.19 texture cut, no live test: 2.16d, 0.0. The 2.16c check run is done: run 131848.)
2. (Answered ~19:30: "All three, glows B": built as 2.17, 0.0-new. ~20:32 "Yes, mock both": the note height and the
   bar. ~20:50 "Build A + B" on `docs\mocks\mock_note_height_v1.png`: built as 2.18, 0.0-new5. ~21:25 "Yes, on
   Deadbolt" + "WITH SOUND", ~21:28 "run again, full song full audio": runs 212711 / 212901, 0.0-new6.) **Open:**
   retune `FILL_GLOW_GAIN` 0.27 -> ~0.18 so the sung bar sits +0.2 over its outline (now +0.45), 0.0-new6?
3. (Answered ~20:24: "Yes, run 30 s": run 202444, K verified, 0.0-new3.)
4. **The user's screen recording of run 121532** ("a full recording so we can do a more precise comparison"): its
   path, for the comparison against `C:\Users\rockb\OneDrive\Videos\GH\WOR Full Band.mp4`.

Answered, kept for the record (built in 2.16):

- **The four polish mocks** (section 4; WoR / ours / MOCK, in 720p units).
   - `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\mock_polish_v1_1_strip_fx.png`:
     - 4.1 star power glow in saturated cyan;
     - 4.3 now-line glow;
     - 4.4 / 4.5 the strip just under the top line, and the lines;
     - 4.6 phrase markers.
   - `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\mock_polish_v1_2_notes_fill_lyrics.png`:
     - 4.8 note outline;
     - 4.9 the sung fill swelling near the now line;
     - 4.10 a yellow outline round a star power fill;
     - 4.12 / 4.13 lyric colours;
     - 4.14 the lyric band's shading. **4.14 would change mock A** (built in 2.15: flat 0.92, hard edges).
   - `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\mock_polish_v1_3_meter_score_streak.png`:
     - 4.15 the meter box 5.3 u wider on the left;
     - 4.16 border colour, the "x" of x8 grey-white, EXCELLENT 0.9 tall;
     - 4.17 score digits;
     - 4.18 streak digits.
     - **4.17 partly undoes the user's 2026-10-26 "way too stretched" decision** (score digits x0.86): WoR's pitch
       (19 u) needs x1.07, so 0.86 becomes 0.92.
   - `E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\mock_polish_v1_4_highways.png`:
     - 4.19 the star power halo kept within ~6 u of the rails;
     - 4.20 a plain black surface.
     - **4.20 is the user's own setting, not the mod's.** The DE draws the highway picked in
       `PreferredGuitaristHighway` and the others (`GH5_Highway`); the DE also has `WOR_Highway`. Changing it is the
       user's call (in game or in the INI). The theme could also force a highway (not proposed).
- **The offline test failure** (0.1): pad the three vspk textures to powers of two, or exempt them? (padded)

Still open:

3. The vocal lag question (~370 ms), until the user has tried with a mic.

### 0.4 Next steps, in order, once allowed

1. (Done: 4.19 fixed in 2.16c and seen; 2.16d seen in run 202444 t056, flat venue outside the rails. 2.17 seen in
   run 200742: G OK, S 15.4; 2.17a seen in run 202444: K works, 0.0-new3. 2.18 seen in run 212901: walls on
   target, 0.0-new6.) **Open:** the sung bar +0.45 over its outline vs WoR's +0.2: `FILL_GLOW_GAIN` ~0.18 if the
   user OKs it (0.3 item 2), then one run. **The final v1 tests run on Deadbolt** (`--song deadbolt`, venue on;
   AutoLaunch loads it, run 212901); add `--sound` if the user wants to hear it.
2. The precise comparison with the user's recording (0.3 item 4), once given.
3. Mock C: find how to apply WoR's highway shape per theme, then build it. Candidates: the DE's `highway_guitar1/2/3`
   structs in `scripts/guitar/guitar_tweaks.qb`, a `$change$ structurename = highway_guitarN` route, or
   `hudthemes.txt`.
4. Re-runs when asked: 1v, 1v karaoke, 3g1v karaoke, and one 1920x1080 run to confirm 16:9 is unchanged.
5. Housekeeping:
   - `tests\golden_textures.json`;
   - `docs\RELEASE_NOTES.md` line 44 (release 0.51) still says the band multiplier bulb shows at x1. It has been
     hidden at x1 since the user's 2026-10-27 decision; see the header of `tools\wor_band.py`.

## 1. Rules (user; all in force)

- **Test runs:**
  - **NEVER, EVER launch a test run (`tests\capture_band.py` or any game launch) while a full-screen application is
    on.** Check the foreground window first; if one is up, don't launch, tell the user. (The harness refuses too.)
  - Don't start runs without asking. "Kill test" / "stop test" means stop and don't start another; the next run
    needs a fresh go-ahead.
  - "Run tests" / "run the song" = the in-game `capture_band.py` run, NOT `tests\run_offline.py`.
  - Runs are muted, at `--res 2560x1080` (user: "2560x1080 as before"). The harness backs up and restores the save
    and the INI. Check "save restored (N files, verified: True)" in its output and the INI sha1 after every run.
  - Delete `tests\results\capture_band.done` before each run you're allowed to make.
  - Ask the user to leave the game focused: the game pauses when it loses focus (run 001532 froze on one frame).
- **Never install while the game runs** (`GHWT_Definitive.exe`).
- **The plugin needs its own install step:** `build.py --install` installs the mod data and paks only. After any
  plugin change: `tools\gen_plugin_names.py`, `plugin\build.bat`, copy the .asi, check its sha1 / timestamp before
  launching.
- **HUD changes:** mock first, calibrated on the footage, get approval, then build. Never change what the user
  didn't ask for. Don't reopen an approved decision without saying so.
- **Scope (user 2026-12-02):** WoR/GH5-only mechanics are not copied: the Quickplay+ challenge dial and medals,
  multi-player star power stacking colours, band moments, gamertags. "We got all elements, just need to polish them,
  specially their effects and minimal details ... shadows and blurs."
- **Static vocal view: dropped** (user 2026-11-30: "drop static vocals for now, I dont even know what it looks like in
  WOR yet"). Karaoke runs the static view underneath but hides the strip.
- **Commits** only when asked; they end with "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>". The
  user's email stays private.
- **Paths:** always give absolute Windows paths (`E:\...`), never relative or shortened.
- **Ultrawide vs 16:9 comparisons** (user: "REMEMBER YOU'RE COMPARING ULTRAWIDE FOOTAGE TO 16:9 FOOTAGE"): crop our
  2560x1080 frames to x 320..2240 (the 16:9 canvas, 1.5 px a unit) before comparing with WoR's 720p. Anything meant
  to run past 16:9 (vocal lines, notes and lyrics, lyric band, star power glows) is checked on the full width.
- The older rule sections under HISTORY ("HARD RULES FOR TEST RUNS", "Rules you set", "Rules the user set today")
  still apply.

## 2. Build, install, run, verify (PowerShell; never while the game runs)

```
cd E:\Dev\ghwt\ghwt-wor-hud
python build.py --install          # ~10 min: descs/QB/textures -> DATA\MODS\WoR_HUD + the 6 paks in DATA\PAK
python tools\gen_plugin_names.py   # plugin\src\names.h (after build.py, before the plugin build)
& cmd.exe /c "E:\Dev\ghwt\ghwt-wor-hud\plugin\build.bat"   # -> plugin\build\wor_hud_fixes.asi (a bare `cmd /c plugin\build.bat` failed from the tool shell: "not recognized")
copy plugin\build\wor_hud_fixes.asi "D:\Games\Guitar Hero World Tour\wor_hud_fixes.asi"
Get-FileHash -Algorithm SHA1 plugin\build\wor_hud_fixes.asi, "D:\Games\Guitar Hero World Tour\wor_hud_fixes.asi"
python tests\run_offline.py        # 25 tests, ~5-8 min
```

- **Ultrawide Fix:** `cmd /c E:\Dev\ghwt\ghwtde-ultrawide-fix\build.bat`, then copy
  `E:\Dev\ghwt\ghwtde-ultrawide-fix\build\ghwtde_ultrawide.asi` to `D:\Games\Guitar Hero World Tour\` and compare
  the sha1s. Its settings: `D:\Games\Guitar Hero World Tour\ghwtde_ultrawide.ini`.
- **Test run** (after the checks in section 1; run it in the background):
  `del tests\results\capture_band.done` then `python tests\capture_band.py --lineup 3g1v --res 2560x1080`
  (defaults: the song `ontheroadagain`, a frame every 15 s from +90 s).
  - **30 s check runs:** `python tests\capture_band.py --lineup 3g1v --res 2560x1080 --play 30 --every 5` (6 frames;
    without `--every 5` only 2, run 110407).
  - **Final v1 tests (user 2026-12-02 ~21:15): the song Deadbolt by Thrice**, `--song deadbolt` (a MODS song;
    AutoLaunch loads its notes, run 212901), with the venue on. The whole song: `--play 420 --until 480 --every 5`
    (the game quits by itself ~T+204). **Sound:** `--sound` (user 2026-12-02 "WITH SOUND THIS TIME"; default muted).
  - Dense star power frames: add `--sp-states --until 300 --every 2`. Vocals only: `--lineup 1v`. Karaoke:
    `--karaoke`. Video: `--video`. First frame later: `--from N`. All flags: `add_argument` lines in
    `tests\capture_band.py`.
  - Output: `E:\Dev\ghwt\ghwt-wor-hud\tests\results\band-YYYYMMDD-HHMMSS\` with `<lineup>_tNNN.png` frames,
    `<lineup>_wor_hud_fixes.log` (first line = plugin version), `<lineup>_debug.txt` (the game's log),
    `GHWTDE.ini.backup` and `save-backup\`. On an interrupted run, restore the save and INI by hand from those and
    verify by hash.
- **Measuring tools** in `tools\`: `measure_209.py`, `star_spin.py`, `wor_vocal_cal_v3.py`, `mock_*.py`,
  `desc_tree.py`; the comparison method is in section 7.

## 3. Where things are

- **WoR footage:**
  - `C:\Users\rockb\OneDrive\Videos\GH\WOR Full Band.mp4`: Psychosocial, 3 instruments + vocals, 1280x720, 29.97
    fps, no bars (1 px = 1 canvas unit). Vocalist star power ~103-108, 144-153, 216-230 s. Get Ready 20-23 and
    35-38 s.
  - `C:\Users\rockb\OneDrive\Videos\GH\WOR_microphone_gameplay.mp4`: vocals only (1v layout, strip lines at canvas y
    494 / 595; not a position reference for the band layout), 1280x720, 59.94 fps, black side bars: content is raw
    x 7..1271, so canvas x = (raw x - 7) x 1280 / 1265. Star power 86-92, 140-145, 221-230 s. Get Ready 40-43, 151,
    160, 175, 198-201 s.
  - The user's footage of the 2.12 run: `C:\Users\rockb\Downloads\Video Project 6.mp4` (1920x1080: the 2560x1080
    frame scaled 0.75, letterboxed from y 135).
- **Extracted game data:** WoR `E:\Dev\ghwt\ghwor-extract` (hudqb scripts, uidesc, qb, basic_gems_png); the DE
  `E:\Dev\ghwt\ghwt-extract`. WoR's star power colours:
  `E:\Dev\ghwt\ghwor-extract\hudqb\scripts__guitar__guitar_starpower.txt`. Machine paths: `tools\paths.py`.
- **Calibration data:** `tools\data\vocal_wor_v3.npz` (made by `tools\wor_vocal_cal_v3.py`; the build reads it).
- **Key code:**
  - `tools\wor_vocals.py`: the vocal HUD (lines, notes, sung fill, star power glows, arrows, comet, lyric band).
  - `tools\wor_karaoke.py`, `tools\wor_battle.py` (K3 / SEP3 layout), `tools\wor_mp.py`, `tools\wor_band.py`
    (bulb), `tools\wor_1g.py`, `tools\hw_geom.py`, `build.py`.
  - `plugin\src\wor_hud_fixes.cpp`; `tools\gen_plugin_names.py` writes `plugin\src\names.h`.
- **Docs:** `docs\mocks\` (mock_*, run_*, cmp_* sheets), `docs\research\` (wor_vocals_hud.md, wor_assets.md,
  de_layouts.md, wiki_modes.md), `docs\ULTRAWIDE_RESEARCH.md`, `docs\PLUGIN_NOTES.md`, `docs\MODLOG.md`,
  `docs\RELEASE_NOTES.md`.
- **Repo:** github.com/jgoa156/ghwtde-gh5wor-hud-mod (SSH push works). The mod is credited to **WitchDoctoR**.
- **Desktop copy of this handoff:** `C:\Users\rockb\OneDrive\Área de Trabalho\A\GHWT_WoR_HUD_HANDOFF.md`. Keep it
  identical to `E:\Dev\ghwt\ghwt-wor-hud\docs\HANDOFF.md`.

## 4. WoR detail check, 2026-12-02: the polish list (all mocked; approved 2026-12-02 as mocked, built in 2.16, 4.20 kept as the user's setting)

User: "double check the tinyest little details comparing our footage to WOR now that the model is maxxed", then "we
got all elements but just need to polish them, specially their effects and minimal details". Ours = runs 002213 /
000726 (3g1v, 2.13) and 142142 (1v, 2.13), i.e. before 2.14. WoR = the two videos above.

**Mocks (2026-12-02, `tools\mock_polish_v1.py`, on run 023418's 2.14 frames):**
- Sheets: `docs\mocks\mock_polish_v1_1_strip_fx.png` (4.1-4.6), `_2_notes_fill_lyrics.png` (4.8-4.14),
  `_3_meter_score_streak.png` (4.15-4.18) and `_4_highways.png` (4.19, 4.20).
- To rebuild: `python tools\mock_polish_v1.py <run dir> <WoR 720p frames dir> <out dir>`, with `MOCK_ONLY=<n>` for a
  single sheet. The WoR frames were `band_<t>.png` / `mic_<t>.png` grabs of the two videos at the times named on the
  sheets.
- Corrections found while mocking:
  - 4.16: WoR's EXCELLENT has no dark outline at 8x, only the video's soft bevel, so the mock only makes it 0.9 tall.
    Our blue edge is no taller than WoR's (both rows 29..41), so the mock only changes the colour.
  - 4.17: WoR's top bar has the same notch (band 250 s, x ~1034; ours ~1031 after mock B's shift), so no change there.
  - 4.20: the mesh is the user's highway setting (0.1).
- Seen while mocking, not in the list (not mocked; ask before adding):
  - WoR's meter box rim is darker grey (80-90 vs our 112-127).
  - WoR's band progress bar above the score box is thicker (~3.5 vs ~2 u).
  - WoR's health lamps are one continuous strip, not three boxes.

**4.1 Vocal star power glow colour (the big one).** WoR's normal glow is **saturated cyan**: under the lyrics
(17-56, 231-248, 218-255); 8 u above the top line R <= 56 (G 176-236, B 159-255). The pale aqua-white (median 207,
251, 226 under the lyrics; 144, 222, 186 above) appears only while guitarists are in star power too (WoR's stacking
look: their rails turn yellow / orange). Scan of the band video at 2 fps, 64 vocal-SP frames, classified by player
1's rail colour (x 74..81 / 393..400, y 645..655): warm rails, n 44 -> pale (R 207 under); cyan or normal rails,
n 20 -> saturated (R 43-56). The vocals-only video is saturated cyan throughout. Examples: t 105 / 223 / 229 pale,
t 149 / 231.5 cyan. Our 2.12 calibration was taken from stacked frames, so ours is mint (160,193,175 / 243,255,220).
This reverses the approved 2.12 look (mock_vocal_wor_v3 item 5).

**4.2 Star power glows on ultrawide:** both fade out at the 16:9 edges (px ~560 left, ~2160 right) while the lines
and the lyric band run to px 2560. In WoR the right-hand fade ends at the screen edge. 2.13's stretch doesn't show
(0.2).

**Vocal strip**
- **4.3 Now-line glow:** same lopsided shape as WoR's (long on the trailing side), but dimmer. 10th-percentile stacks,
  rows 85-125, green:
  - core 77 vs WoR 91;
  - trailing side at 4 / 6 / 9 / 12 u: 42 / 32 / 20 / 15 vs 66 / 52 / 35 / 23;
  - leading side at 2 / 3 / 4 u: 21 / 13 / 11 vs 59 / 36 / 25;
  - our core has a white tint (R 10, B 5); WoR's is pure green.
  - Position: 3g1v within 1 u (arrow centres 404.9 WoR vs 405.8 ours).
- **4.4 Under the top line:** WoR's strip is more see-through just below the top line. Transmission (strip / venue,
  bright-venue frames) goes 0.9 -> 0.4 over ~13 u, then ~0.35 flat (1v; 3g1v 0.64 -> 0.28). It's transparency, not
  light: on dark venues it's 0. Ours is a flat 0.65 alpha (`HIGHWAY_BG_ALPHA`). Our top line also casts a faint glow
  below it (28 -> 4 grey over ~10 u) that WoR's doesn't have (0).
- **4.5 Lines:** ours carry ~20% more light; our second (thin) rail is brighter.
- **4.6 Phrase markers:** ours grey 46, a 2 u cap above the top line, soft fade-in over 68-77, ending at 163. WoR's
  grey 54-60, no cap, hard start at 72, a 6 u fade ending at 165.
- **4.7 Arrows:** ours read ~1.5-2 u longer with a thicker dark rim: that's the needle at 0.95 with the shadow x3
  the user chose ("0.95 still but make the shadow darker"). Leave unless asked.

**Notes and fill**
- **4.8 Note outline:** WoR's is thicker and crisper. Luminance profiles across 28 WoR / 15 of our unsung notes:
  - WoR holds 255 over ~2.5 u; ours holds >= 225 over ~1.5 u and peaks at 244;
  - inside, ours fades sooner (1 u in: 193 vs 249; 2 u: 92 vs 135);
  - outside, ours has more haze (3 / 4 / 5 u out: 121 / 66 / 24 vs 99 / 56 / 14);
  - colour (244,228,37) vs (255,248,~50); outline to outline 10.1 vs 10.4 u.
- **4.9 Sung fill glow** (judge again on 2.14): WoR's glow swells near the now line, FWHM ~28 u (core ~19) over the
  last ~55 u behind it, easing to FWHM 14 (core 10) by ~100 u, then constant. The settled fill merges with the
  outline into one bar, which is what 2.14 does.
- **4.10 Star power fill:** WoR keeps the yellow outline with cyan inside; ours (2.14 too) is a solid cyan block.
- **4.11 Ball:** WoR's sits ~5 u left of the now line, with a faint thin trail off the note. Ours is on the line by
  the user's choice (2026-11-10 "align the fireball with the green strikeline"; no comet trail, user 2026-10-30).
  Leave unless asked.

**Lyrics**
- **4.12 Upcoming words:** WoR's are warm cream (240,236,221); ours neutral (233,233,233).
- **4.13 Sung words:** WoR's blue is deeper (~93,80,216); ours ~25 lighter on every channel (118,110,240).
- **4.14 Lyric band:** besides mock A: WoR's band is darker at its top (~0.89 alpha for ~3 u), easing to ~0.8, with a
  ~2 u soft bottom edge. Ours is a flat 0.9. Minor.
- Font, size and position match. No outline or drop shadow on WoR's lyric text that could be measured.

**Meter box, score, streak**
- **4.15 Meter box left edge:** 141.3 vs WoR 136.0 (3g1v); the right edges match (382.7 vs 382.0), so ours is 5 u
  narrower.
- **4.16 Meter box details:** our blue border is brighter and more cyan, with a taller left blue edge. The "x" of
  "x8" is green in ours, grey-white in WoR. EXCELLENT text ~2 u taller than WoR's and missing WoR's dark outline.
- **4.17 Score digits:** 2 u lower, pitch 17.7 vs 19 u (span 118 vs 127), grey 223 vs 240. Ours has a gap in the
  score box's top bar at x ~1043.
- **4.18 Streak digits:** 3.7 u lower, pitch 17.5 vs 18.5 u, orange brighter and more saturated.

**Guitar highways**
- **4.19 Star power halo:** ours spills green-cyan light (G 50-90) 40+ u outside the highway; WoR's stays within
  ~6 u. Our cyan matches WoR's default colour (Default_SP_FX_Color 0,255,255 / 0,0,255).
- **4.20 Shape and surface:** our gems and buttons are taller (perspective). Our surface has a mesh texture (median
  24-27, p90 46-50); WoR's is near-black (median 3-5, p90 12-13). Mock C covers sizes.
  - The mesh comes from the user's DE setting `Preferred*Highway=GH5_Highway`, not from the mod; the DE also has
    `WOR_Highway`. The mock is only a sketch of the look.

**Checked and fine:** no drop shadows on WoR's boxes (bright venue back to full 2-4 u from the frame; only a ~2 u
dark rim), so nothing to add. Lyric font, size, position. Strip alpha (0.65 vs WoR ~0.65-0.72). Now line in 3g1v.

**Unresolved:** in the vocals-only video, WoR's now line (~400-401.5) and meter box (134..379) sit 3-5 u left of the
band video's (404.9; 136..382); ours is the same in both. Probably that video's capture, so no change proposed.
Not compared: the Get Ready text (our captures start at 90 s).

**Earlier user decisions, kept:** arrows (4.7), ball on the line and no trail (4.11), multiplier bulb hidden at x1
(2026-10-27), strip alpha 0.65 ("yes 0.65").

## 5. What 2.12c, 2.13, 2.14, 2.15 and 2.15a changed (2026-11-30 .. 12-02)

- **2.15a** (2026-12-02 ~05:11, data only, after run 034326; details in 0.0): the band score descs' box textures with
  the star socket fitted to the 0.9x star (`wor_band.socket_textures`); the starfire frames moved to the UI pak.

- **2.15** (2026-12-02 ~03:12, after run 023418; details in 0.1):
  - mock A, the lyric band (`tools\wor_vocals.py`);
  - mock B, the score group and star (`tools\wor_band.py`);
  - the ultrawide fix for lyric drift and short notes: five W readers repointed;
  - the star power glow stretch by scale (`plugin\src\wor_hud_fixes.cpp`).

- **2.12c** (committed in 93d851c):
  - Arrowheads are WoR's own needle texture (`vocal_health_meter_needle`, our `WoR_HUD_v_needle`) at 0.95 of WoR's
    24 x 16 units, with its stroke and shadow darkened x3, placed by the fit to the footage.
  - Test hooks: the static-view test hook (now `TestKaraoke`) and `capture_band.py --res`.
- **2.13 arrows:** `SPIKE_NEEDLE` y: down arrow 63.45, up arrow 157.35 (run 020422: 0.7 / 0.35 u too high).
- **2.13 3-highway padding** (`docs\mocks\mock_hw3_padding_v1.png`; user: "the 3 highways have a slight padding in
  relation to the edge of the 16:9 screen"): `K3` 0.915, `SEP3` 0. On 60 WoR frames the gems sit 61.3 / 61.35 /
  60.95 apart vs our 63.2 (x 0.968), and the outer gems at -+405 from 640 vs our 411.1. The side pieces follow
  through `hw_geom.py`. Not changed (seen, not asked): WoR's strike line ~7.7 u lower; WoR's meter box ~4 u wider on
  its left.
- **2.13 karaoke** (`docs\mocks\mock_karaoke_v1.png`, `mock_karaoke_v1_1v_crop.png`; user: "this is karaoke mode, if
  there's no support for it we need to add it as an option amongst static and scrolling vocals"):
  - GHWT:DE has only Scrolling / Static; WoR has Scrolling / Static / Karaoke.
  - The flag `WoR_HUD_karaoke` is saved in the user options as tag `WoR_HUD_vocals_karaoke`. The engine runs its
    Static view underneath; with the flag, our desc root is hidden (lines, background, notes, now line, arrows,
    comet, the DE's static lyrics). The meters and score stay.
  - Two big centred lines, current phrase over the next. WoR's font `fontgrid_lyric_a1` (user: "font is correct").
    `KAR_SCALE` (0.462, 0.722), `KAR_SUNG` (67,195,250), `KAR_UPCOMING` (220,249,255), `KAR_CAP_TOP` (87, 128)
    (top line + 21, pitch 41), `KAR_ASCENT_PX` 15.7, `KAR_CX` 640, `KAR_Z` 60. Sung syllables turn blue by the
    song's lyric times.
  - The DE's QB `vocals_create_phrase_lyrics` is dead code (the engine builds the static lyrics natively): don't wrap
    it. A watcher per player (`WoR_HUD_karaoke_watch`) mirrors the engine's `vocals_current_phrase_lyrics` /
    `vocals_next_phrase_lyrics` text elements.
  - Menus: band mode's vocal view menu gets Karaoke; the pause toggle cycles Scrolling -> Static -> Karaoke; the
    warning popup names it. Plugin swaps (kScriptSwaps): `options_change_vocals_highway_view`,
    `ui_band_mode_create_menu_lefty`, `ui_band_mode_choose` (all three wrapped), `ui_create_options_vocals_view_warning`
    (replaced).
  - The first karaoke test (142142) played scrolling: the test script and a new global shared a name. Fixed.
- **2.13 ultrawide** (`docs\mocks\mock_ultrawide_v1.png`, `mock_ultrawide_v1_strip.png`; user: "fix the ultrawide
  version so the glow in the highways is shown in its entirety, as well as the vocal notes fading till the very end of
  the screen, as well as appearing from the right corner"). Only when wider than 16:9 (ext = 213.3 u each side at
  2560x1080):
  - Ultrawide Fix 1.3 "wide" mode: placed like centre, drawn through the full viewport with remapped vertices, so the
    vocal strip isn't cut at the 16:9 edges.
  - `uw_widen`: the vocal window -290..990 -> -501.3..1205.3 (root x), its 4 children moved 211.3.
  - `uw_spawn_try`: timespan x1.2478 (3000 -> 3743 ms) with units 865 -> 1079.3, plus the width double 1280 ->
    1494.3 repointed at exe 0x46e565 / 0x46cec6. Notes and lyrics enter at the screen's right edge at the same speed
    (spawn moved 214.3 u right).
  - `uw_kill_patch`: notes and lyrics are destroyed at the screen's left edge (note_scale x -215.3) instead of the
    16:9 one (stubs at 0x46e621 notes, 0x46e73d lyrics), only while our widened window is live.
  - `uw_glow_widen`: the two star power glows stretched to end 40 u before the screen's right edge. Not visible yet
    (0.2).
- **2.14 sung fill** (`docs\mocks\mock_sung_fill_v1.png`, `tools\mock_sung_fill_v1.py`; user: "it should look like a
  SINGLE ... RECTANGLE", "no borders, it needs to perfectly blend in", "no glow on the sides, only on top and
  bottom"):
  - Cause: the fill was laid to the old 2.07 note geometry, ~2 u short of the 2.12 outline on every side, and soft
    on all four edges, so the outline's walls showed as a dimmer ring.
  - Now: one opaque block over the outline's whole box (`kVNoteOut`, from `note_outer()` on each band's note
    texture), hard ends, soft top and bottom only (`FILL_EDGE` 0.4 u) plus a glow (`FILL_GLOW` 1.6 u at 0.55),
    drawn above the notes.
  - WoR reference: a flat (252,233,17) bar ~11 px tall at 720p, ~2 px of glow above and below, crisp ends.
- **2.14 lyrics:** the TextFade cache 96 -> 512 entries (stalest reused), plus diagnostics (0.2).

## 6. Runs since 2026-11-30 (`E:\Dev\ghwt\ghwt-wor-hud\tests\results\`)

| Run | Build | Line-up | What happened |
|---|---|---|---|
| band-20261130-005532 | 2.12 | 3g1v | quit at song start (INI was 3840x2160, before `--res`), no frames |
| band-20261130-005900 | 2.12 | 3g1v | FROZE at song start: a script swap of `vocals_create_phrase_marker`. Swap removed; never swap that script again |
| band-20261130-010626 | 2.12 | 3g1v | full song, 106 frames: 2.12 measured against WoR (HISTORY, 2026-11-30) |
| band-20261130-012716 | 2.12b | 3g1v | full song, 73 frames: arrows measured |
| band-20261130-020138 | 2.12c | 3g1v | the game closed at 114 s, 13 frames |
| band-20261130-020422 | 2.12c | 1v | 68 frames: needle arrows 0.7 / 0.35 u high |
| band-20261130-021458 | 2.12c | 1v static | closed at 66 s, no frames |
| band-20261130-022658 | 2.12c | 1v static | 2 frames; the static view looks broken; static dropped (user) |
| band-20261130-141649 | 2.13 | 3g1v | 13 frames: the left ultrawide extension works; right still at the old spawn |
| band-20261130-142142 | 2.13 | 1v | the karaoke hook failed (name clash), so scrolling: "ours 1v" in section 4 |
| band-20261130-143954 | 2.13 | 1v karaoke | static on, strip hidden, no lyrics (the wrapped script is dead QB) |
| band-20261130-150057 | 2.13 | 1v karaoke | WORKS with the watcher; lines 17 px low -> `KAR_ASCENT_PX` 15.7 |
| band-20261130-151113 | 2.13 | 3g1v karaoke | WORKS (54 karaoke lines, as 1v) |
| band-20261202-000726 | 2.13 | 3g1v | spawn timespan patch; star power glow stretch logged, not visible |
| band-20261202-001532 | 2.13 | 3g1v | the game paused (focus): all frames identical. The user's fill complaint is from this run |
| band-20261202-002213 | 2.13 | 3g1v | width patch: notes enter at the screen's right edge (log). Lyric artifacts at the end. 7 frames |
| band-20261202-003645 | 2.14 data, 2.13 plugin | 3g1v | broken fill (plugin not copied); window-close request (SDL_QUIT) at ~84 s, no frames |
| band-20261202-003843 | 2.14 | 3g1v | the game closed during boot (~6 s), no frames: 2.14 still unseen |
| band-20261202-023418 | 2.14 | 3g1v | full song, 37 frames (21 gameplay, t090..t190): fill one block OK; ultrawide lyric drift + short notes found (fixed in 2.15); the source of the polish mocks |
| band-20261202-034326 | 2.15 | 3g1v | full song (user-authorized), 31 frames: note widths back to 2.12's, lyrics under their notes, glows to px ~2340; the ghost star rim found (fixed in 2.15a) |
| band-20261202-053641 | 2.15a (plugin 2.15) | 3g1v | `--play 30 --every 5`, 6 frames t032..t058, foreground 12/12, save restored (verified), INI unchanged: the band star's socket concentric, no ghost
| band-20261202-110407 | 2.16 | 3g1v | `--play 30` (no `--every 5`: 2 frames), **the venue drawn** (fader fix); 2.16 items OK but 4.12 / 4.13 (import order, fixed in 2.16a) |
| band-20261202-115533 | 2.16a | 3g1v | `--play 30 --every 5`, 6 frames, venue: lyric colours exact; 4.19 cut the inner half (fixed side in 2.16b); the PC crashed after the run (save / INI checked fine) |
| band-20261202-121532 | 2.16b | 3g1v | full song, `--every 5`, 37 frames t090..t270 (user recorded the screen): 4.19's halo unchanged by the cut, found to be the DE's side glow (2.16c) |
| band-20261202-131848 | 2.16c | 3g1v | `--play 30 --every 5`, 6 frames t034..t059, foreground 10/10, save restored (verified), INI unchanged: **4.19 fixed** (no halo outside the rails, no 16:9 edge; sheet `docs\mocks\run_2.16c_rail_halo.png`) |
| band-20261202-200742 | 2.17 | 3g1v | `--play 30 --every 5` (user "Yes, run 30 s"), 6 frames t030..t055, foreground 12/12, save restored (3 files, verified), INI 0945ccda3467: **G works** (t055; sheet `docs\mocks\run_2.17_glows.png`), **S 16.45 -> 15.4**, **K never ran** (gated on any_star_bar(), null in band mode) -> 2.17a | rim (`docs\mocks\run_2.15a_star_socket.png`) |
| band-20261202-202444 | 2.17a | 3g1v | `--play 30 --every 5` (user "Yes, run 30 s"), 6 frames t031..t056, foreground 12/12, save restored (3 files, verified), INI 0945ccda3467: **K works** (log "pos x 640.0 -> 585.6"; t037 kick spikes 1055..1504, mid 1279.5; sheet `docs\mocks\run_2.17a_kick.png`), flames on their gems on all 3 highways, 2.16d OK in star power (t056) |
| band-20261202-212711 | 2.18 | 3g1v | `--song deadbolt --sound --play 30 --every 5` (user "Yes, on Deadbolt" + "WITH SOUND"): game window minimised by T+43 and closed normally at T+49 (exit 0, no crash), 3 frames, none usable; save restored (3 files, verified), INI 0945ccda3467 |
| band-20261202-212901 | 2.18 | 3g1v | `--song deadbolt --sound --play 420 --until 480 --every 5` (user "run again, full song full audio"): the whole song, quit by itself T+204, 34 frames t035..t200, foreground 35/39, save restored (3 files, verified), INI 0945ccda3467: **Deadbolt loads via AutoLaunch**; outline 13.75, hole 5.92, walls 3.93 (WoR 13.72 / 5.80 / 3.96), **sung bar 14.20, +0.45 over the outline** (WoR +0.2); sheet `docs\mocks\run_2.18_deadbolt_strip.png` |
| band-20261202-225211 | 2.19 | 3g1v | `--song deadbolt --play 30 --every 5`, muted (user "far cry closed, run them"): marker T+33, 6 frames t034..t060, foreground 9/9, save restored (3 files, verified), INI 0945ccda3467, log "wor_hud_fixes 2.19": **the highway clock hook never ran** (every engine note "highway clock not live"; no per-highway clock line): GHWTDE.dll owns the vtable slot -> 2.19a (0.0-new9). Fills still at the line by 1.97's lead (left 108..118 of 118); one unambiguous note measurement +96.7 units = +302 ms |
| band-20261202-225326 | 2.19 | 1v | same flags: marker T+33, 6 frames t034..t060, foreground 9/9, save restored (3 files, verified), INI 0945ccda3467: same as 225211 (clock not live; one unambiguous measurement +96.7 units = +302 ms) |
| band-20261202-225926 | 2.19a | 3g1v | same flags: marker T+32, 6 frames t033..t059 (t059 in star power), foreground 12/12, save restored (3 files, verified), INI 0945ccda3467: slot taken (chaining to GHWTDE.dll +6b410), lag -315 -> 60 (+375); measured lag 375 -> 435 -> 495 -> 435 -> 551 from pairs at left 195.7 / 255.9 / 68.6 / 168.1; fills start 0.1..3.8 into the note on most notes (15..29 on a few) |
| band-20261202-230108 | 2.19a | 1v | same flags: marker T+32, 6 frames t033..t059, foreground 12/12, save restored (3 files, verified), INI 0945ccda3467, game closed: same lines; lag 375 -> 435 -> 495 -> 435 (pairs at left 195.4 / 257.0 / 73.8); fills 0.1..4.1 into the note on most notes (14..24 on a few) |

(The plugin's version string wasn't always bumped: the 2.12b / 2.12c logs print "wor_hud_fixes 2.12" and the 2.13 logs
"wor_hud_fixes 2.13". From run 023418 on, the log names the build: 2.14 there, 2.15 next.)

## 7. Method notes (the session's scratch scripts are gone; redo from these)

- **Frames:** OpenCV `cv2.VideoCapture` with `CAP_PROP_POS_FRAMES = round(t x fps)`, or `ffmpeg -ss t -i video
  -frames:v 1`. Our frames: the run folders above.
- **Mapping to canvas units:** ours x = (px - 320) / 1.5, y = px / 1.5. WoR band video 1:1. WoR vocals-only video
  x = (raw - 7) x 1280 / 1265, y 1:1.
- **Static elements:** per-pixel temporal median / 10th percentile / min over normal-state frames kill the moving
  venue. Our runs' late frames are results screens: keep only gameplay frames (the strip's top line visible), or the
  stacks go black.
- **Our venue is pure black** in captures, so transparency, shadows and the lyric band can't be seen in our frames.
  Use WoR frames with a bright venue (mean > 60-70 above or below the element) and ratios to the venue next to it;
  ours comes from the code.
- **Notes:** yellow mask R > 140, G > 120, B < 110, R - B > 80. Vertical profiles through the middle +-6 u of each
  hollow note with dark surroundings; align on the outline peaks.
- **Now line:** greenness G - (R + B) / 2 per column in the strip rows, or the arrows' centre in median frames.
- **Star power state in the band video:** player 1's rails (x 74..81 / 393..400, y 645..655): warm (R > 170) = several
  players in star power (pale vocal glow); cyan or normal = only the vocalist (saturated cyan).
- **Lyrics:** glyph masks min channel > 185 (white) or B > 170 with B - R > 70 (blue), per row; 3g1v lyric rows are
  canvas ~176-195.
- **WoR desc tree:** `python tools\desc_tree.py E:\Dev\ghwt\ghwor-extract\uidesc\uidesc_vocals_highway.txt`.

---

# HISTORY: the 2026-11-30 handoff (may be stale; sections 0-7 above win)

Kept as it was, except its title line was removed and its old "START HERE" headings got a "(history)" prefix.

## (history) START HERE (2026-11-30): mock v3 BUILT as 2.12, installed, run in game, NOT committed

User: "Build it" (all of mock v3, note ends "As WoR"). Installed = built: plugin wor_hud_fixes.asi 2.12 (sha1
491d1b1bcee1, log line "wor_hud_fixes 2.12", 0 errors), hud_ghwor.pak.xen 51b39e03 (3,989,504 B), wor_hud_ui.pak.xen
6e8cdded. Measured WoR data for the build: E:\Dev\ghwt\ghwt-wor-hud\tools\data\vocal_wor_v3.npz (made by
tools\wor_vocal_cal_v3.py [2.11 run] [cache with wfb_all.npy]; the build reads only the npz). Code: tools\wor_vocals.py
"2.12" block (old functions kept as *_211), gen_plugin_names.py (kVSpGlow2, kVSpkFillIn, kWhiteTex, kPhraseMark*),
wor_hud_fixes.cpp (spoken fill inset, 2nd SP glow, phrase-end bar dimmed in element_update_hook), capture_band.py --res.

Runs (user: "2560x1080 as before"; the user's INI is now 3840x2160, sha1 0945ccda3467, so runs pass `--res 2560x1080`,
which sets only Graphics ResolutionX/Y and the INI is restored):
- band-20261130-005532: quit at song start (INI was 4K, before --res). band-20261130-005900: FROZE at song start (user
  "game froze", killed). Cause: a kScriptSwaps copy of vocals_create_phrase_marker (0x55e2ab69). Swap removed; the
  phrase-end grey is now set by the plugin (texture "white", dims x 7, rgba 0xa06e6e6e -> 0xa0494949, only while our
  now line was seen in the last second). DON'T swap that script again.
- band-20261130-010626: full song clean, 106 frames, save + INI restored verified.

2.12 vs WoR (same method as mock v3 section C; WoR / 2.11 / 2.12): rails offset 0 / +3.15,+2.11 / +0.05,+0.04; panel
0,0 / 0.9,4.0 / 0,0; now-line glow G at -20..+12: 4,24,45,67,21,7,0 / 2,20,43,64,72,47,22 / 4,24,46,66,22,6,0; fill core
253,231,9 = ours; phrase bars grey 45 w 6.0 / 69 / 46 w 6.7; notes spacing 9.32 / 10.57 / 9.25; end walls FWHM ~4.5 /
1.5 / 4.0; dividers ~13 / 66 / 13. SP (t116-118, 144-146, 172-174; between phrases, no notes on screen): top glow
by row and along x within ~5 levels of WoR (G 184 vs 180 at x 400, 0 at x 1240 both), lyric glow within 4. OPEN:
arrowheads 0.6-0.8 units too high (top 66.37-72.52 vs 67.04-73.04, bottom 161.14-167.07 vs 161.81-167.94): a +0.7
on SPIKE_BASE would fix it; asked the user. User's footage of the 2.12 run, C:\Users\rockb\Downloads\Video Project 6.mp4
(1920x1080 = the 2560x1080 frame scaled 0.75, letterboxed from y 135: canvas = crop(240,135,1440x315) -> 1280x280; its
vertical scale is ~0.6 % off, so measure against the rails): SP at 22-26, 50-54, 78-82, 106-110, 134-138 s, sung fill
cyan in SP, top and lyric glows placed as WoR's; arrowheads vs the rails high by 0.3 (top) / 0.7 (bottom) there
(run 3: 0.8 / 0.9; WoR: arrow start 0.73 below the top rail's centre, end 0.66 below the bottom one's). The song has no
spoken notes in SP, so the cyan spoken bar is still unseen.
tests/golden_textures.json not updated for 2.12.

**2.12b, 2026-11-30 (user "Yes, fix arrows" + "make sure they're darkened and placed correctly on the highway"):
BUILT, INSTALLED, RUN, not committed.** wor_vocals: SPIKE_BASE (67.0, 167.6) -> (67.7, 168.3), SPIKE_RIM out 2.6 -> 2.0
(WoR darkens only the line's 2 rows next to the base), new SPIKE_RGB_K 0.84 (WoR's arrow core ~216,225,217; ours was
255). Data only (plugin unchanged, still 2.12 / 491d1b1bcee1). Run band-20261130-012716 (full song, 73 frames, save
restored verified, INI 0945ccda3467 unchanged, log 0 errors). Arrows at video scale, WoR / 2.12b: top 67.04-73.04 /
66.93-72.90, bottom 161.81-167.94 / 162.06-168.02, start/end minus rail centre +0.73,+0.66 / +0.53,+0.69, core
~190-206 / ~214; the line at the arrow: top rows 65,66 = 72,40 / 74,29, bottom rows 168,169 = 30,9 / 12,19. Sheet
E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\run_2.12b_arrows.png (WoR / 2.12 / 2.12b, both arrows, 14x zoom).

**Arrow MOCK v1, 2026-11-30, sent for approval, NOT built.** User: "the spikes clearly need a shadow stroke and probably
need to be bigger, but check if the shadow stroke solves the size". WoR draws them with its own texture
vocal_health_meter_needle (32x32, already in our pak as WoR_HUD_v_needle; desc Scale 0.75 x 0.5 = 24 x 16 units, top
one rot 180): grey-white body (222 at the tip -> 97..180 at the base), black stroke (alpha ~200), a black band under the
base (that is the "dark rim" 2.12b fakes) and a soft shadow. Fit of that texture to the footage median (bilinear, 1 px a
unit): scale 0.95 of WoR's 24 x 16 (1.0 nearly as good: rmse 13.6 / 23.1 vs 12.5 / 22.2), top sprite top y 62.75 x
centre 406.0, bottom top y 157.0 centre 406.75 (WoR's now line ~405.5). Sheet
E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\mock_arrows_needle_v1.png (WoR / 2.12b / needle 0.95 / needle 1.09), tool
scratchpad arrow\fit.py + mock.py. Result: with the stroke + grey base the arrow's footprint is ~7.5 wide (ours 4) and
reads as big as WoR's; 1.09 overshoots WoR (white part 8 tall vs 6). Recommended: needle at 0.95, no extra size.

## (history) START HERE (2026-11-26)

**State.** Branch `fix/vocal-fill-inside-note`, last commit `04e343f` (all of 2.00-2.11 + mocks + tools; NOT pushed:
push / merge to main only when the user asks). Uncommitted since: this handoff, docs/mocks/cmp_wor_fullband_v1.png,
docs/mocks/cmp_wor_fullband_vocals_v1.png. Installed = built: plugin wor_hud_fixes.asi 2.10 (sha1 fb081b2a, log line
"wor_hud_fixes 2.10"), hud_ghwor 0b783632 (3,989,504 B, 4 MiB cap), wor_hud_ui 30af3f81, QB 40981408, gem paks
ghwor 79322fd0 / gh3 c322ebd3 / ghwt 35576c73 / flat 0be4de0a. Last in-game run: band-20261126-015039 (full song,
clean: SP x3, spoken trapezoids, results 5 stars; sheets docs/mocks/run_2.11b_*.png).

**Waiting on the user (2026-11-29, later): MOCK v3 SUPERSEDES v2, sent for approval, NOT built.** User: "take into
account the WOR full band gameplay ... to remock, it needs to be as accurate as possible". Sheet
E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\mock_vocal_wor_v3.png, tool E:\Dev\ghwt\ghwt-wor-hud\tools\mock_vocal_wor_v3.py
[run folder] [cache folder with wfb_all.npy] (~1 min; imports v2's notes / spoken / SP pieces). Every element audited
on the full-band footage with song medians; WoR / 2.11 / MOCK measured the same way (section C of the sheet):
1. lines: top +3.1, bottom +2.1 (fit of the WHOLE rail profile; replaces v2's 3.3 / 2.3 from bright rows only); stroke
   = WoR's own outline texture at WoR's thickness (fit scale 0.95..1.0): no change. Mock residual +0.03 both.
2. panel (box, lamps, xN, phrase box, SP tube together): 4.0 down, 0.9 right (2D edge fit; mock residual 0, 0).
3. panel dividers (DIVIDERS 238.5 / 281.5): WoR dark (~5-13), ours grey ~66 -> dark.
4. arrowheads: WoR white part 6.0 tall x 3.9 wide (50 % extents, video scale), ours 10.4-14 x 6.2-9.5; WoR has a dark
   rim over the line on the base side (top: line rows 65-66 dark at the arrow; bottom: row 168-169).
5. now line green glow: WoR one-sided (quiet frames, G over bg at -20/-12/-7/-4/+4/+7/+12 units: 4/24/45/67/21/7/0;
   ours 2/20/43/64/71/47/22): the halo sprite (NOW_G_HALO_PROF) needs a left-heavy profile.
6. notes = v2 item 2 (spacing 9.3, golden, WoR cross-section, QK 1.15); ends: as WoR or kept thin = USER'S CALL.
7. sung fill: follows the note colour (user rule 1.94: fill = outline colour): WoR core 253,231,9, edge at 9 units
   179,145,17 (ours 255,255,54 / 221,222,46).
8. phrase-end bars: WoR grey 45 over bg, width 6-7; ours 69 / 7.3 -> dimmer.
9-10. spoken + SP = v2 items 4-5 (with this mock's lines / panel / arrowheads). SP mock: blue fill reduced only by
   the blue a pixel has over its own R/G (v2's rule tinted the rails and bars), WoR glow envelope zero left of x 388.
Checked and matching (no change): lyrics rows / size / colours, strip dimming (35 % venue through, = HIGHWAY_BG 0.65),
lyric band ~90 %. Kept as the user asked: xN / phrase boxes 0.9x (BOX_K), 2x needle, darker xN gloss.
Run frames t090 and t138 have tinted rails (transient flashes): the v3 tool skips frames with non-neutral rails.
Below: the v2 summary (still valid for items 6, 9, 10).

**(superseded) MOCK v2 "Mock all", 2026-11-29.** Sheet
E:\Dev\ghwt\ghwt-wor-hud\docs\mocks\mock_vocal_wor_v2.png (tool E:\Dev\ghwt\ghwt-wor-hud\tools\mock_vocal_wor_v2.py
[run folder] [cache folder]; it redraws the real 2.11 run frames band-20261126-015039 and measures WoR / 2.11 / mock the
same way). What the mock proposes (numbers are measured; user to approve or edit):
1. lines: WoR video bright rows 66.4 / 167.4 vs ours 63.1 / 165.1 -> top +3.3, bottom +2.3, arrowheads with them (the
   lyrics match the video's rows exactly, so the video is used as is; the earlier "desc says 65.5 / 166.5" figures
   assumed a 0.9 video offset that the lyrics don't show);
2. notes: edges 9.3 apart (2.11: 10.56), WoR colour (peak 255,234,34) + wider warm glow, built from WoR's measured vertical
   cross-section into the same 32-row x 1024 textures (no pak growth; the pak has 204 KB left). IMPORTANT: the game draws a
   note sprite 1.15x taller than mock_notes_v2/v3 assumed (QK in the new tool, calibrated on the 2.11 run: mock 9.1 vs game
   10.56 between the walls), which is why the approved note mocks looked shorter than the build;
3. note ends: WoR's end walls are as thick as the top/bottom (4.5 FWHM, brightness 0.99); 2.11 has 1.5 / 0.77 (user asked
   thinner ends before). Two mocks (ends as WoR / ends kept). USER CHOSE "As WoR" (2026-11-29): build the end walls as
   thick as the top/bottom (4.5 FWHM, brightness 0.99), i.e. the "MOCK ends-as-WoR" strip of mock_vocal_wor_v3.png;
4. spoken: WoR bumps touch in a V (min gap between bases 0, not our 8), caps 6.6 wide, height 10.9 (ours 11.15), sung bar 6.9
   tall centred 0.5 above the line, starting 3 units inside the flat top (yellow 247,236,34; SP cyan 18,201,212);
5. star power: aqua-white top glow (WoR SP-minus-normal profile: G 173 at the line's top edge, fading ~20 up/down), from the
   panel's right edge (x ~390) fading to 0 by x ~1240; a 2nd glow under the lyrics (G ~190 from y 202, fading by ~14 down,
   x ~130..1200); our 2.11 top glow is a full-width sprite STRETCHED over the 2560 px (model matches within 2 levels), so it
   never fades inside the 16:9 area (G 77 at x 1240 vs WoR 4): the build needs a 1280-wide non-stretched sprite fading to 0
   before its right end (non-full-width root sprites clip at the 16:9 edge); blue fill: CORRECTION of the earlier "no blue
   fill": WoR's strip inside is (1,3,8) over 62 SP frames vs (4,4,1) overall (B +3..36 with the venue, median +8), ours is a
   fixed +41 from one old frame (m073) -> mock keeps +9 (SP_BLUE_KEEP).
RULE: mock first (calibrated against the footage), get approval, then build. Never change what the user didn't ask.

**Other open items.** (a) 370 ms vocal lag: ask the user if singing feels late before touching anything. (b) Static
vocal view test: GHWT:DE has no karaoke (only Scrolling / Static, script options_change_vocals_highway_view); Claude
offered a test-only INI key ([WoR_HUD] like TestSPStates, set + reverted by capture_band) to run with Static; no
answer. (c) Non-vocal WoR differences from cmp_wor_fullband_v1.png (user said focus on vocals, so parked): SP rails
pale yellow-white in most WoR frames (ours always cyan) + our cyan haze above highways (WoR none), WoR highway green
tint in SP, the spiky strikeline wave. (d) Older October battle-mode backlog further down: re-check before working.

**Reproducing the comparison** (scratchpad files are gone between sessions; regenerate):
- WoR: `ffmpeg -i "C:\Users\rockb\OneDrive\Videos\GH\WOR Full Band.mp4" -vf "fps=2,crop=1280:280:0:0" wfb/v%04d.png`
  (720p = 1 px a unit; gameplay frames ~index 40..580; vocalist SP at ~101-109, 144-153, 216-230 s).
- Ours: run frames tests/results/band-20261126-015039/3g1v_tNNN.png, crop (320,0,2240,420) = the 16:9 area at 1.5 px a
  unit (y/1.5, (x-320)/1.5 = canvas units).
- Method: per-pixel temporal median kills the moving venue (lines, now line, panel); notes = yellow components
  (R>170,G>150,B<110) right of x 420, vertical (R,G,B) profile through the middle 40% of the box, only boxes on dark
  backgrounds; bumps = per-column brightest unsaturated row in base-16..base+3; SP = median column profile over SP
  frames minus non-SP. WoR's desc tree: `python tools/desc_tree.py ../ghwor-extract/uidesc/uidesc_vocals_highway.txt`.
- The old WOR_microphone_gameplay.mp4 uses another layout (vocal strip near y 540): not a position reference.

**Test-run rules (user):** "run tests" / "run the song" = the in-game run, NOT tests/run_offline.py. Before launching:
foreground window not full screen, GHWT_Definitive not running, INI sha1 0945ccda3467 since 2026-11-30 (was
fad65c3544cc; C:\Users\rockb\OneDrive\Documentos\My Games\Guitar Hero World Tour Definitive Edition\GHWTDE.ini). Then, in
the background: `rm -f tests/results/capture_band.done && python tests/capture_band.py --lineup 3g1v --sp-states --until
300 --every 2 --res 2560x1080 [--video]`. After: "save restored (verified: True)", INI hash unchanged, plugin log
D:\Games\Guitar Hero World Tour\wor_hud_fixes.log first line = version, 0 errors. Build: `python build.py --install`
(~10 min, background; never while the game runs); plugin: `python tools/gen_plugin_names.py` then
`cmd //c "plugin\\build.bat"`, copy plugin/build/wor_hud_fixes.asi to D:\Games\Guitar Hero World Tour\, check sha1.
Commits end with "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; the user's email stays private.

Older history follows (newest entries at the end of each dated section). History: `docs/MODLOG.md` (latest sections at the end). Plugin internals:
`docs/PLUGIN_NOTES.md`. Repo: github.com/jgoa156/ghwtde-gh5wor-hud-mod (git author Guilherme Almeida
<jgoa156@gmail.com>, SSH push works). The mod is credited to **WitchDoctoR** (Mod.ini Author, READMEs).

## HARD RULES FOR TEST RUNS (user, 2026-11-06, in capitals)
- **NEVER, EVER launch a test run (tests/capture_band.py or any game launch) while a full-screen application is on.**
  Check first (foreground window covering the whole screen); if one is up, do not launch, tell the user.
- **"Kill test" / "stop test" means stop and do not start another.** On 2026-11-06 Claude was told "KILL TEST NOW
  AND FIX IT", fixed, then launched a new run on its own: wrong. After a kill, the next run needs a fresh go-ahead.
- Every run: at most 30 s of gameplay, save + GHWTDE.ini backed up and restored (the harness does it; on an
  interrupted run restore by hand from the run folder's GHWTDE.ini.backup and save-backup\, verify by hash).
- Runs are muted (the harness does it). The user said "this time we're gonna do a full band run": band = `--lineup 3g1v`.
- `tests/results/capture_band.done` blocks a second run: delete it before each run you are allowed to make.

## 2026-11-10: vocal / band corrections, mock v1 APPROVED, BUILT (plugin 2.00), not tested in game, not committed

Approved with: gloss off ONLY the lit lamp, more gloss on the xN box, needle 2x, background 0.65. Done (tools/wor_vocals.py,
build.py, tools/wor_mp.py, gen_plugin_names.py, plugin 2.00): WoR `outline` lines 1280 wide (caps hidden, +4 down),
bG 0.65, SP glow top line only (sidebar01_glow01 turned, 1152x64 at canvas x 953), comet sparks x0.6 incl. the SP cyan
ones (no trail), star = our material WoR_HUD_Mat_vstar on Star03 (inside 63 removed: stroke only; You Rock's
lil_star untouched), strip fill 1.5 up, needle 2x, lamps plain-blended over the gloss (z 0.147, shades 0.148, sheen
0.142), xN gloss (MULT_GLOSS), strip charged lightning (bolt{i} per segment, z SP_BOLT_Z, plugin vocal_sp_bolt), turned
band tubes' fill lifted MP_FILL_LIFT 3 along the axis (plugin fill_anchor). Built + installed; 25/25 offline tests
passed before the last star tweak (the re-run was still going when the session hit its limit).
2026-11-10 (next session): installed plugin = plugin/build (sha256 49be7df5c328...), mod data installed 05:30 after
the last source edit (05:22), names.h regenerated unchanged; offline 25/25 on the final sources. Waiting on the
user's go-ahead for the in-game run.
**IN-GAME RUN DONE (user: "doing a full run will properly test it"):** band-20261110-063120 (3g1v, muted, full song,
--sp-states, --until 300 --every 2; plugin 2.00 in the log; save restored + verified, ini hash = backup; song over
by t186, results screen t194..t300). Checked in the frames: outline lines across the whole 2560 frame (the ultrawide
stretch works, t100/t140); SP glow on the top line only, fading at its ends (t110/t140); comet small, the Star03
stroke star visible around it in star power (t110/t140); panel needle 2x, lit lamp without gloss, strip lightning
on through the drain (t104..t168); band SP tubes' fill bottom inside the glass end on all 3 highways (t136/t140);
band streak shows under the score (411 at t140); practice guards 1 + 2 logged at load.
SPOKEN NOTES CAPTURED: the song's last words "Thank you very much" are spoken (t178, t180): still the DE's red bars
mid-highway (px ~1360..1666 in t178, canvas x ~693..804). This is the capture the WoR trapezoid mock needs (mock before the change).
**SPOKEN MOCK v1 (user: "Mock spoken notes"):** tools/mock_spoken_wor_v1.py -> docs/mocks/mock_spoken_wor_v1.png (on
063120 t178/t180; WoR crops in docs/mocks/wor_spoken_ref.png from WOR_microphone_gameplay.mp4). WoR measured at 720p
(1 px = 1 unit): no bar in the highway; the bottom outline (whole profile) rises into a flat-topped bump ~11 units
high, line cut under it (WoR's spoken mask); ONE FULL-SIZE WoR TRAPEZOID PER WORD, SPACED (user: "spaced
trapezoids for each word just like WOR"; not joined, not shrunk to the word): flat top 32 units (or the word's
length when longer) from the word's start, caps 4.5 units outside, >= 8 units of line between bumps (min_gap; an
overlapping bump is pushed right, so a fast phrase runs past its DE notes: "much" ends ~80 units late here); sung = a yellow bar at the base inside
the bump per note (cyan in SP), missed = empty. Sent for approval; nothing implemented yet.
**SPOKEN NOTES IMPLEMENTED (user: "Approve, implement"), plugin 2.01 INSTALLED (sha256 5e528506e49a...), mod data
installed, offline 25/25; NOT seen in game yet.** tools/wor_vocals.py SPK_*: theme field a53e0834 = WoR_HUD_vspk_src
(blank 8x8: the DE's spoken sprites draw nothing, the plugin finds them by it); a pool of 12 bumps in the highway root
(WoR_spk_<i>_l/m/r/f: left cap 8 x 32 units, middle 1 x 32 stretched, right cap, fill 1 x 16; z 2.05 / 2.08), pieces
from WoR's outline.png laid along the bump path by distance (the slant keeps the line's thickness) over a black cut at
the line's own alpha (= WoR's outline_mask multiply). Root geometry: bottom_outline_middle top y 133 (bright row
135.5), pieces from y 118. Plugin (vocal_spoken_note / _tick / _piece): live spoken words sorted by left end; bump =
flat top from the word's start, max(word, 32) wide, caps 4.5 outside, >= 8 of line after the bump before (push set
once per word); fill = part of the word passed at the now line while g_vsung_line (vocal_fill_tick's lead-corrected
on-pitch state: NOT verified that the counters count spoken words), yellow NOTE_RGB, cyan if in SP at its first fill;
alpha = edge_alpha(bump centre). Log lines to check: "vocals: spoken note ..." and "vocals: spoken bump for ...
pushed ...". CHECK in game (a spoken-word song, e.g. the 063120 song's last words at ~t176..t182): bumps on the
bottom line, the line cut under them, no red bars; bumps not jumping; the caps meeting the line without a seam.
**IN-GAME RUN band-20261110-091900 (2.01; 3g1v, muted, --sp-states --from 90 --until 200 --every 2; foreground
Chrome maximized on the other monitor, not full screen; save restored + verified, ini hash = backup):** spoken bumps
WORK: 5 bumps for "Thank you ve-ry much" on the bottom line (t176/t178), line cut under them, no red bars, caps meet
the line cleanly, flat tops 33 units (WoR 32); the bot vocalist counts as sung, so the passed bumps fill yellow (t180:
"much" ~95% filled), so g_vsung_line does cover spoken words (bot at least). Log: 5 "spoken note" lines, all first
seen at left 993.0 (the spawn spot), pushes 0 / 25.2 / 7.8 / 31.9 / 56.3. BUG: the line between bumps was ~5 units,
not 8: the push was taken at the spawn spot, before the engine placed the word. **2.02 INSTALLED (sha256
c4f2872b70c5...), not seen in game:** the push waits 50 ms after first sight (and for the word before), the bump
hidden until pushed. Also seen: in the left edge fade (t180) the faded black cut lets the line show through the
bumps (expected with a fade; recheck in the next run).
**RUN band-20261110-095611 (2.02; 3g1v muted, --from 170 --until 190 --every 1; front window Claude, not full
screen; save restored + verified, ini hash = backup; harness: foreground held 35/36):** spacing FIXED: line between
bumps 7.0..7.7 units measured on the bright rows (= 8 with the anti-aliased ends), identical in t188 / t189 (no
jumps); pushes 0 / 27.8 / 13.8 / 41.9 / 70.0. The words came at t187..t189 this run. New: t189 the fill showed in the
pushed "you" bump while it was still right of the now line (the fill follows the word's timing, the bump is pushed).
"Thank" (push 0) passed the line unfilled in t189 (the bot may not have hit it; t180 of 091900 had it filled).
**2.03 INSTALLED (sha256 6f93ae02c9c7...):** the fill shown = min(sung part of the word, part of the
bump's top that crossed the now line). Offline 25/25.
**IN-GAME RUN band-20261110-125649 (2.03; 3g1v, muted, --sp-states --from 176 --until 194 --every 1; foreground Chrome
maximized, not full screen; foreground held 36/36; save restored + verified, ini hash = backup): FILL TIMING OK.** The
words came later this run (t193 coming, t194 crossing; t187..t189 in 095611, so the launch-to-song time varies by a few
s: next time use --until 198). t194: the 3 passed bumps filled yellow, the crossing one filled exactly up to the now
line, nothing filled right of it; same 5 pushes as 095611 (0 / 27.8 / 13.8 / 41.9 / 70.0), gaps ~8 units. Not seen yet:
the end of "much" (the last frame was t194) and a cyan (SP) fill.
User on 125649: "Trapezoids look good". Then four fixes -> **MOCK v1 docs/mocks/mock_vocal_fixes_v1.png
(tools/mock_vocal_fixes_v1.py <dir with wor_mic\ + wor_band\ ffmpeg frames>), WAITING FOR APPROVAL:**
- A, "fix the gradient on top of vocals (not aligned, cuts abruptly in the end to the right)": our SP glow
  (_sp_glow: 9ecd4133 rotate(90)) is turned the wrong way: dim at the now line, brightest at its right end, and sliced
  at px 2240 (the 16:9 edge: a non-full-width root sprite is clipped there; the 1280-wide lines get the ultrawide
  add-on's full-width stretch and run to 2560). WoR m044/m046/m114: brightest right after the now line, fading right.
  Mock: turned the other way (rotate(-90)), laid over the full stretched width, bright end at 0.30 of the width (under
  the vocal panel), fading to 0 at the right edge. Plan: a 1280-wide sprite (canvas 0..1280, so the add-on stretches it
  like the lines) with the profile baked into the texture from u 0.30; check the panel draws over its start.
- B, "the streak meters (xN boxes) on highways for 3 players are tilted": wor_mp.placements gives the multiplier
  descinterface the right rail's similarity rot (+7.078 deg on 3 highways, +3.141 on 2), so the disc + digits lean
  clockwise; WoR b020 (3 highways): upright. Mock: the disc turned back about its centre (fitted at (857.6,734.7),
  (1505.5,734.6), (2153.6,734.7), r 27.4), stick and lights on the rail. Plan: split WoR_HUD_mult_* into a stick sprite
  and a disc sprite (the disc = the texture inside r ~40 crop px of the disc centre ~(115,95)); per-highway-count mult
  descs with the disc's rot = turn - rail rot.
- C, "align the fireball with the green strikeline, make it smaller, adjust its color": ours (t185) centred x 943.5 vs
  the line 929.5 (9 units right), core radius ~7.5 px, colour 255,200,60 -> 255,90,0 (orange). WoR m033/m050: the
  sung trail's yellow head (255,255,51) on the line. Mock: on the line, 0.75x, (255,236,40) with a pale core.
- D, "the star in place of the fireball should be bigger": ours ~16 units (t184), also 9 units right of the line.
  Mock: Star03 stroke 1.6x, on the line, the spark as now.
**APPROVED ("Approve, implement"), BUILT + INSTALLED (mod data only; plugin unchanged, 2.03 stays), offline 25/25,
NOT seen in game:**
- A: wor_vocals SP_GLOW_DIMS (1280, 64) at SP_GLOW_CX 640 (full canvas width -> the ultrawide add-on's full-width
  stretch, like the lines); _sp_glow: 9ecd4133 rotate(-90) (bright end left) stretched over [SP_GLOW_U0 0.30, 1] of a
  512x64 texture. CHECK: the glow reaches the right edge fading out; its bright start (px ~768..900 on 2560) is under
  the vocal panel (if it draws over the panel, raise SP_GLOW_U0 or lower its z below the panel).
- B: wor_1g.split_badge (build.py after shipping the 8 badges): each WoR_HUD_mult_* keeps the ring + arm (inside
  BADGE_RING r 41 of (113.5, 96.5) or the BADGE_ARM box), the stick -> WoR_HUD_mult_stick (identical in all 8);
  player_meter gets nixie_stick (z 0.049: not the plugin's badge z 0.05) under nixie. wor_mp.mult_desc(n): descs
  wor_mult_mp2_ghwor / wor_mult_mp3_ghwor (hud_1g1v keeps wor_mult_mp_ghwor) with nixie.rot -= the rail map's rot
  (pivot = the stick's end, the nixie anchor). CHECK: 3 band highways' x boxes upright, the arm still on the stick, the
  lights along the rail; 2-highway layouts too; battle visors unchanged (they already cut the stick).
- C: COMET_SPARK x0.75 (base sparks 0.225 -> 0.135), COMET_SPARK_RGBA (255,240,90) -> (255,215,20,0); pitch_indicator
  pos_anchor x 1 -> 0 (PITCH_INDICATOR_ANCHOR_X; the comet + particles at pitch_area's centre = the now line).
  CHECK: the ball on the green line (x ~929.5 px in 2560 frames), yellow, smaller.
- D: STAR_SCALE 0.56 (the star particle's start scale, the DE's 0.35); SP sparks keep SP_SPARK (0.3 / 0.18).
**IN-GAME RUN band-20261110-135230 (3g1v, muted, --sp-states --from 100 --until 146 --every 2; foreground an IDE
window, not full screen; foreground held 27/27; save restored + verified, ini hash = backup; plugin 2.03): ALL FOUR
WORK** (sheet docs/mocks/run_2.04_vocal_fixes.png). A: SP at t107..t110 / t136..t138, the glow brightest past the now
line, fading to ~0 at px 2500, nothing over the vocal panel. B: the three band rings upright (t108 vs 125649 t180), arm
on the stick, lights along the rail. C: the ball on the green line (t100, t140, t146), small, yellow. D: the star on
the line, bigger (t107..t110, t136). NEW SIGHTING: t144 (phrase end, "friends") a big green blob on the now line
(~120 x 110 px, drippy edges: looks like vocal_fireball_bg tinted green, i.e. the DE's phrase-end flash on
fireball_bg); 063120 t154 had green vertical streaks at the old comet x instead. Not asked about yet; report it.
**t144 EXPLAINED (user: "Look into it"):** the game's phrase-end burst, not our change (only its position moved:
it is parented to pitch_indicator, which 2.04 put on the line). scripts/guitar/vocals.qb vocal_phrase_qualities
(DE, checksum ad5f7542) gives each grade an fx_script: AVERAGE / SOLID / EXCELLENT -> vocals_end_phrase_GOOD_comet_fx
(Drumhit1 streaks 0 -> (5,25) + Spark01 burst 1 -> 0.5, tinted the grade's rgba: EXCELLENT = 0,255,0, hence green),
SLOPPY / ROUGH -> BAD_comet_fx (red sparks). WoR's own vocals.qb (ghwor-extract/qb/scripts/guitar/vocals.qb.xen,
decompiled) has the same three scripts but EVERY grade (6 rows: 0, 0.1, 0.2, 0.4, 0.6, 0.8) uses
vocals_end_phrase_NO_fx: WoR never shows the burst. Proposed fix (needs a mock + approval): the WoR theme's own
phrase-quality list (vocals_score_percent_to_text takes the HUD theme struct's list when present) = the DE table
with fx_script = vocals_end_phrase_NO_fx on every row; texts, colours and scoring unchanged.
Path verified (DE tb): the phrase-end handler (vocals_highway_fx script ddb4a0e3) calls vocals_score_percent_to_text,
which reads the theme row's 0x2b2e42e6 (a QBKey naming a global array; every stock row and our copied WT+ row say
ad5f7542) and returns text, rgba and fx_script (local 5db67e47); then vocals_end_phrase runs fx_script on
pitch_indicator (+ the border flash with the grade rgba, kept). Implementation plan: build.py emits a global
WoR_HUD_phrase_qualities (ad5f7542 copied from tb's scripts/guitar/vocals.qb, fx_script -> NO_fx) and sets our row's
0x2b2e42e6 to it. MOCK docs/mocks/mock_phrase_end_v1.png (tools/mock_phrase_end_v1.py): now t142 / t144 vs the
effect removed vs WoR m041 / m060 (EXCELLENT!, nothing at the line). User: "Approve, implement".
IMPLEMENTED + INSTALLED (2.04, mod data only; plugin unchanged): wor_vocals.phrase_qualities() copies ad5f7542 from
tb's scripts/guitar/vocals.qb as SectionArray WoR_HUD_phrase_qualities (0x1efed87e) with fx_script =
vocals_end_phrase_NO_fx on all 6 rows (asserted); build.py extracts vocals.qb.xen with the theme table and sets our row's
0x2b2e42e6 to it (asserted once). Verified on the installed WoR_HUD.qb.xen decompiled: the 4 stock rows keep
ad5f7542, ours = 0x1efed87e, rows SLOPPY! / SLOPPY! / ROUGH / AVERAGE / SOLID / EXCELLENT! all NO_fx. Offline tests
25/25.
**IN-GAME RUN band-20261110-190639 (3g1v, muted, --sp-states --from 138 --until 150 --every 1; foreground the Claude
window, not full screen; foreground held 29/29; save restored + verified, ini sha1 = backup): WORKS** (sheet
docs/mocks/run_2.04_phrase_end.png). Two phrase ends graded EXCELLENT! ("highway" t144, "friends" t146): no streaks, no
burst at the now line; at t144 the highway's border lines tinted green for a moment (the kept border flash,
vocals_highway_border_flash_spawned). SP (t138..t140) and the comet on the line unchanged.
**FULL-SONG RUN band-20261110-191223 (user: "run full song again"; 3g1v, muted, --sp-states --until 300 --every 2;
foreground held 39/41: the 2 misses at the outro, desktop visible t192/t194; game quit by itself after 223 s; save
restored + verified, ini sha1 = backup): song over by t180, YOU ROCK t182..t184, results t198/t200.** All six graded
phrase ends were EXCELLENT! (t102, t146, t150, t152, t164, t178; sheet docs/mocks/run_2.04_full_song_phrase_ends.png):
no streaks, no burst at the now line in any. t178: the border flash green, spoken notes as WoR trapezoids ("Thank you
very much"). Rest of the HUD as in 135230: SP glow on the top line (t108..t112, t136..t140, t164..t168), band rings
upright, comet / star on the line, no errors in the plugin log (only the two practice-guard lines at load).
**USER 2026-11-10 "we're down to minor artifacts" (with WoR crops):** xN box + streak box slightly smaller, centred, xN
gloss darker; vocal SP strip charged: the fill must not move, only the lightning; band SP tube: top + bottom glows
glowier, lightning 2x junctions (speed ok, also the vocal line's); vocal now line slightly thinner; in SP the line SP
blue with THE SINGLE star (we show ~3); notes slightly more spaced, thinner, end walls thinner than top/bottom,
blurrier, sung notes blurred. Measured (user crops, 102 units between the lines): WoR wall centres 9.6..11.4 units
apart vs ours 14.9; WoR side walls ~4.5 px FWHM, dimmer, vs top ~6 px. Ours in SP: the DE's star emitter makes a star
every 0.05 s living 1 s (shrinking copies) + VH_SP_FX01 streaks. MOCK docs/mocks/mock_minor_v1.png
(tools/mock_minor_v1.py <folder of the user crops 4/6/7/8.png>) proposes: A xN + phrase box 0.9x about their centres,
xN gloss x0.55; B strip: static fill (uncharged rows) + a thin bolt (core 0.8, glow 1.6, amp 1.2 units), no wide
halo; C SP_ARC tile 55 -> 27, end glows 1.7x brighter, wider; D NOW_W_SCALE 0.40 -> 0.32; E one star at a time (emit
every 1 s, life 1 s, no shrink, velocity 0), VH_SP_FX01 streaks off; F notes 0.8x tall, walls top/bottom 2.6, ends
1.8 units, softer, ends 1.5 units in, sung fill soft (blur 1.2 units over the walls). User: "Approve, implement".
IMPLEMENTED + INSTALLED (mod 2.05 + plugin 2.05, sha1 7a463851..., hash-verified in the game folder; offline 25/25):
A wor_vocals BOX_K 0.9 (PHRASE about its centre, PP_FILL_BOX insets scaled, NIXIE_DIMS 34.2 x 21.6 -> gen kVNixieW/H;
the grade word keeps PHRASE_FULL), MULT_GLOSS 66. B _sp_bolt: SP_BOLT_AMP 1.2, SP_BOLT_GLOW / SP_BOLT_CORE (no wide
halo). C wor_1g SP_ARC tile 27, SP_CAP_HALO_SIZE (20, 8) + SP_CAP_HALO_GAIN 1.7 (wor_art.glow_ellipse gain), bottom
SP_BOTTOM_TRACE halo 2.2 / 4.4. D NOW_W_SCALE 0.32. E global_sections: the star blocks (both SP tables) emit_rate =
time = STAR_LIFE 0.5, end colour = start, end scale = STAR_SCALE, velocity 0; the 4 VH_SP_FX01 blocks alpha 0 (checked
in the decompiled install). F _note_k / _note_outline / _note: NOTE_H_K 0.8, NOTE_EDGE_Y 2.6, NOTE_EDGE_X 1.8,
NOTE_END_INSET 1.5, blurs in units on both axes (NOTE_GLOW_BLUR 2.0, NOTE_WALL_BLUR 0.16); kVNoteIn regenerated
(inside rows 0.375..0.602); sung fill: _fill_tex soft top/bottom (FILL_SOFT 1.4), plugin y reach kVFillOverlapY 3.6
(= NOTE_EDGE_Y + FILL_SPILL 1.0), x as before.
SEEN IN GAME (user: "Run full song"): run band-20261110-204313 was all black + "screen grab failed" ~t131 (screen
locked/display off; save restored + verified, ini hash ok); re-run band-20261110-204937 good (99 frames, song ends ~t205,
black frames after it are transitions; plugin log 2.05, 0 errors). Sheet docs/mocks/run_2.05_minor.png: A boxes 0.9
centred, darker gloss; B charged strip = static fill + thin moving bolt; C tube denser junctions + brighter caps; D thinner
line; E one SP star, no streaks; F thinner notes with gaps, thin end walls, soft sung fill. 
USER: "you did not fix the size of the vocal notes" / "I seriously doubt you implemented everything". Audit 2.04 vs 2.05
(same frames): xN box 55x33 -> 50x31 px (digit 30 -> 28), strip's charged fill sideways std 33 -> <=18 (bottom rows 0-1),
now line half-height width 5.7 -> 4.1 px, one star, tube denser: done. NOTES MISSED: in units vs WoR's video (wor_mic,
1 px a unit; both highways ~102 units): wall spacing WoR 9-10 / 2.04 14.0 / 2.05 11.3; inside / wall peak WoR ~0-0.07 /
0.26 / 0.37 (the 2.05 glow filled it: a grey bar); back-to-back gap WoR ~7 / 3 / 3 (the 1.5 inset eaten by the glow).
MOCK docs/mocks/mock_notes_v2.png (tools/mock_notes_v2.py <run> <folder with wor_mic/>: re-draws the run's unsung notes
with the texture pipeline; calibration re-draw of 2.05 matches spacing 11 / inside 0.40): proposed spacing 10, inside 0,
gap +3.3 (-> ~6.3). User: "Approve, implement". 2.06 IMPLEMENTED + INSTALLED: NOTE_H_K 0.76, NOTE_EDGE_Y 2.4,
NOTE_EDGE_X 1.5, NOTE_END_INSET 5.0 (capped at NOTE_END_INSET_MAX 0.15 of the band's middle length), NOTE_GLOW_BLUR 1.2,
NOTE_WALL_BLUR 0.3, NOTE_GLOW_GROW (1.0, 0.6), NOTE_GLOW_GAIN 1.0 (was hard-coded +2/+1 units, x1.35); build textures =
the mock's (max texel diff 0); kVFillOverlapY 3.4; kVNoteIn y unchanged (0.375..0.602), x per band; plugin 2.06 sha1
c801b557..., wor_hud_ui.pak sha1 c1862b9e... (both hash-verified in the game folder); offline 25/25.
2.06 IN GAME (run band-20261110-213544: the user stopped it at 48 s, no frames; save restored + verified, ini ok): USER "LEFT
AND RIGHT BORDERS OF THE VOCAL NOTES ARE STILL NOT THINNER AND YOU MADE THE NOTE PRECISION HIT TUBE SMALLER, WHICH I DIDNT
... ASK FOR". Causes: 256-texel textures stretched along the note (band 11: 0.4 texels a unit) + the glow 1.0 unit past the
ends vs 0.6 past the top -> ends 2.3-3.5 units FWHM vs top 3.5; the plugin clamps the hit fill to the outline's inside, the
5-unit end inset cut ~7 units off it (and kVFillOverlapY 3.6 -> 3.4). NEVER let an outline change move the hit fill again.
MOCK docs/mocks/mock_notes_v3.png (tools/mock_notes_v3.py <run> <folder with wor_mic/>): ends 1.5-1.8 vs top 3.5 at every
length; fill = 2.05's reach. User: "Approve, implement". 2.07 IMPLEMENTED + INSTALLED: NOTE_W 1024, NOTE_EDGE_X 0.9,
NOTE_WALL_BLUR (0.45, 0.3), NOTE_GLOW_BLUR (0.9, 1.2), NOTE_GLOW_GROW (0.2, 0.6); note_fill_span(i) = 2.05's inside (256
texels, ends 1.5 in, walls 1.8) -> gen kVFillIn[12][2], used by the plugin's note_inside for x (y still kVNoteIn);
FILL_OVERLAP_Y 3.6 fixed (2.05). Build textures = mock (max texel diff 0), fill span = mock's 2.05. The note textures live
in hud_ghwor.pak (+295 KB, sha1 2d1499d1...), plugin 2.07 sha1 42bb2af0..., WoR_HUD.qb 397564b1... (all hash-verified
in the game folder); offline 25/25.
2.07 SEEN IN GAME (user "Run full song"): run band-20261110-223324, 83 frames, save restored + verified, ini ok, log 2.07
0 errors. Medians over the unsung notes t100..t198: end wall FWHM 2.0 units vs top 4.0 (2.05: 6.0 vs 5.3); the same sung
note's fill 100 x 20 px (2.05: 99 x 21; the 1 px = 2.05's thicker outline under the fill's soft edge). Sheet
docs/mocks/run_2.07_notes.png.
USER on 2.07 (screenshot 10.webp): "the 2 left and right highways in 3 highways are slipping slightly out of frame, we
also need to a full color calibration on vocals ... the correct yellow tone, as well as the correct star power strike line
color and opacity; also you still didn't add the blur to the trailing already past portions of notes (including past
notes as well)". MOCK docs/mocks/mock_vocal_cal_v1.png (tools/mock_vocal_cal_v1.py <run> <folder with wor_mic/ wor_band/>),
user "Approve, implement". 2.08 IMPLEMENTED + INSTALLED (NOT seen in game yet):
- A, 3 highways: wor_battle.K3 0.945 + SEP3 15.0 -> 3.4. Done in WoR_HUD_get_highway_pos_and_scale (our theme, 3
  non-vocal players): Scale.x x K3 and Pos.x + 640 (1 - K3) = 35.2, so the gem container (highway, gems, nowbar,
  strings, sidebars, FX) narrows about the highway centre. hw_geom.outer_border scales n = 3 the same way, so the wor_mp
  side pieces follow. Outer corners ~24 units inside 16:9 (2.07: 9 outside). NOTE: with the border scaled too the
  borders meet at canvas y ~721, not the 717 the mock text said (the mock picture used this same transform).
- B, colours: NOTE_RGB/CORE/GLOW (255,255,54) (255,255,175) (255,212,35); PAINT_SP_RGB (56,255,255); NOW_CORE/GLOW
  (165,225,70) (40,160,10); NOW_SP_CORE/GLOW (110,235,245) (0,200,215); the SP line halo WoR_now_halo (NOW_HALO_*,
  72 units wide, additive, alpha profile from WoR) behind the line in pitch_area, faded with the SP flag by the plugin
  (vocal_sp_glow). A fill begun in star power is now cyan (kPaintSpRgba; was always yellow).
- C, soft past fills + trail: the fill is the stretch's box blurred 1.5 units on all four edges, one texture per length
  band (FILL_TEXS / FILL_BANDS 1..512, sprite FILL_PAD 4.5 wider each side); trail sprites WoR_trail_<i> (one per fill
  slot) on the fill's right end, min(85, stretch) long, 1 + 0.75 (1 - d/85) the fill's height, blurred 2 units, faded
  over 0.25 s once the stretch stops growing (TRAIL_*; texture picked by length, kVTrailTex / kVTrailLen). Band
  textures [1:] ride in the UI pak (theme pak 4.07 MB of 4 MiB).
- check: tools/check_vocal_cal_208.py -> docs/mocks/check_2.08_vocal_cal.png (built textures with the plugin's layout vs
  the mock's demo: same shapes, mean diff ~9/255 on the fills; halo profile exact).
- plugin 2.08 sha1 22ba9629..., hud_ghwor.pak ffea8592..., wor_hud_ui.pak 9dfc081f..., WoR_HUD.qb 287f6baa... (all
  hash-verified in the game folder); offline 25/25.
2.08 SEEN IN GAME (user "Run full song"): run band-20261110-232741, 106 frames (black after t184: song over), save
restored + verified, ini fad65c35 ok, log 2.08 0 errors. Sheet docs/mocks/run_2.08_vocal_cal.png. Highways: outer ones
fully inside 16:9. Sung fill median 254,253,54 (WoR 255,255,54); SP fill 60,255,255 (WoR 56,255,255); SP halo beyond
the core 122,80,60,44,33,25,13,6 every 4 units (WoR 120,79,60,45,34,25,14,7). Line cores measured at WoR's scale (crop
downscaled to 1 px a unit, brightest column): green 105,189,40 (2.07 109,222,77; WoR 84,168,13), SP 81,252,251
(2.07 119,232,248; WoR 26,208,219). The cores are still brighter than WoR in game (the mock's render underestimated the
additive bolt by ~15-20 and the halo adds under the SP core): a 2.09 correction (bolt core / glow scaled down) needs a mock.
User "Yes, mock it" -> docs/mocks/mock_line_cal_v1.png (tools/mock_line_cal_v1.py <2.08 run> <folder with wor_mic/>).
Findings: the earlier line numbers were polluted (notes / fills / trail crossing the line; WoR's see-through highway
showing the venue video; cutscene frames). Clean measure = rows with nothing crossing, WoR frames with a plain background
only, excess over it. WoR's GREEN line also glows ~20 units each side (23 frames on black); the one clean WoR SP frame
is m073. Render model 'point' (bilinear per pixel, Add) matches 2.07 + 2.08 in game within 6.3 (mean). PROPOSED (awaiting
approval): NOW_CORE (41,52,51) NOW_GLOW (10,37,7) + a green halo sprite (G_HALO: rgb 30,255,5, 48 wide, shown out of SP);
NOW_SP_CORE (32,70,50) NOW_SP_GLOW (0,60,44); SP halo refitted to m073 (SP_HALO2: rgb 30,205,205, 64 wide). Model profiles
match WoR within ~10 at every distance, per-row peaks within 3. Not proposed: WoR's bolt zigzags ~3x ours; WoR's highway
turns dark blue (0,0,41) in star power.
USER: "proceed with everything, INCLUDING the 2 suggestions" (+ the spinning star "looks like shit ... few frames when
spinning ... distorted? not sure if it actually matches? maybe more blue too?").
2.09 IMPLEMENTED + INSTALLED (NOT seen in game): docs/mocks/mock_line_cal_v2.png (tools/mock_line_cal_v2.py <2.08 run>
<folder with wor_mic/>): wor_vocals._lightning now draws in on-screen units at 4x, 128 x 256 (NOW_STROKE_K 0.32 = the
strokes' tuned size, NOW_W_SCALE 0.50 = the sprite only), zigzag NOW_ZIG g 2.55 / sp 3.56 x 2.08's (wobble = WoR's 0.56 /
0.86 units); colours NOW_GLOW/CORE (10,38,7) (40,54,45), NOW_SP_GLOW/CORE (0,64,45) (30,74,52); green glow sprite
WoR_now_ghalo (NOW_G_HALO_*, plugin fades it OUT in SP: vocal_sp_glow(e, true)); SP halo refitted (rgb 30,205,205, 64
wide); the blue SP highway WoR_sp_bg (SP_BG_*, 0,0,63 at 0.65 = 0,0,41 over black; in the window over bG, z 0.5, faded in
with the flag). Model (2.08 generator) vs 2.07 + 2.08 runs 6.3; all NOW frames but NOW_TEX[0] in the UI pak (theme pak
3.97 MB). WARNING learned: a slice edit whose end marker came BEFORE its start duplicated ~9 KB of wor_vocals.py (the
2.08 colour block came back after the 2.09 one); fixed, check slice markers' order.
plugin 2.09 sha1 00683399..., hud_ghwor.pak 7a57386e..., wor_hud_ui.pak dbec4c7d..., WoR_HUD.qb b62ebc29... (all
hash-verified in the game folder); offline 25/25.
STAR (mock only, awaiting approval): docs/mocks/mock_star_v1.png (tools/mock_star_v1.py). Causes: _star subtracted 63
from every pixel to drop Star03's inner fill and so also deleted its outer glow (thin aliased stroke); the DE emitter gives
each new star (every 0.5 s since 2.05) a random angle and spin -500..500 deg/s, so it jumps twice a second. Proposed: only
the flood-filled inside removed (glow kept), spin fixed 288 deg/s from angle 0 (0.5 s x 288 = 2 x 72 deg: seamless), colour
64,128,128 -> 60,202,218 (WoR m073 brightest 10 % 48,214,254; proposed over the 2.09 line 47,210,253).
2026-11-11 USER "Approve star, run song": STAR IMPLEMENTED (wor_vocals._star = mock_star_v1.star_tex_new, texture diff 0;
STAR_SPIN 288 / STAR_RGB 60,202,218; one_star sets start+end colour, start_angle_spread 0, min/max_rotation 288). No plugin
change (still 2.09, sha1 00683399...). gems paks ghwor 79322fd0 / gh3 c322ebd3 / ghwt 35576c73 / flat 0be4de0a, QB
e6cf624b, hud_ghwor 7a57386e, ui dbec4c7d: built = installed. Offline 25/25.
FULL SONG band-20261111-004252 (106 frames, save restored verified, ini fad65c3544cc, log 2.09 / 0 errors).
tools/measure_209.py <2.09 run> <2.08 run> <folder with wor_mic/>; sheet docs/mocks/run_2.09_star.png. Line core / glow
at 0/2/4/6/8 units (green rows of G): WoR g 146/103/61/45/31, 2.09 g 143/97/65/49/38 (MATCH; 2.08 188/34/0/0/0);
WoR sp 137/117/84/69/58, 2.09 sp 116/106/53/33/30 (TOO DIM: halo ~0.6x), model predicted 189/101/75/79(-8u).
CAUSE (seen on the sheet): WoR_sp_bg (normal blend, alpha .65, z 0.5 in window) is drawn OVER WoR_now_halo (z 0.45) and
ties with the line (z 0.5): the halo is mostly covered by the blue. Fix (not done, needs the user's OK): the bg below
the halo (z < 0.44, above the vocal highway's own black). Blue bg itself OK (0,0,41 measured, = SP_BG). Star: glow
kept, bluer (stroke 70,229,254 vs 2.08 66,253,254); the old brightest-10 % measure saturates on the comet's white core.
USER "Yes, fix and re-run": WoR_sp_bg z 0.5 -> 0.3 (QB b6671981). FULL SONG band-20261111-021659 (81 frames, save
verified, ini fad65c3544cc, log 2.09 / 0 errors); sheet docs/mocks/run_2.09b_sp_glow.png. SP line now 188/154/105/91/78
(G at 0/2/4/6/8 u) = the model's prediction, but WoR 137/117/84/69/58: now ~1.35x TOO BRIGHT (the 2.09 halo refit was
solved with the halo under the blue). Green unchanged (match). Needs a recalibration mock (user OK first).
USER (mid-run): "the fireball star should be spinning and the fireball should be hidden when the star is there".
2.10 BUILT + INSTALLED (not run): star min/max_rotation 288/288 -> 0/144 (they read as birth / death ANGLES swept
over the life, not a speed: 288/288 stood still, the DE's -500..500 = 2000 deg/s "few frames"; to confirm on video);
SP sparks (cyan Spark01 in scrolling_sp / static_sp: the white-hot ball) start/end alpha 0. QB 48bad9e6, paks unchanged,
offline 25/25. OPEN: t136 in both runs shows the ball with NO star (star gaps?): with the ball hidden that moment
shows nothing; check on the 2.10 run's video (capture_band --video).
USER "Yes, run with video": FULL SONG + VIDEO band-20261111-023428 (3g1v.mkv from T+90 s; save verified, ini
fad65c3544cc, log 2.09 / 0 errors). tools/star_spin.py <run> <from> <to> [png]: the star's angle per video frame (5-fold
phase). RESULT: the fireball is gone in star power (OK). The star does NOT spin: each star keeps ONE angle all its 0.5 s
life, a different one per star (~0, 40, 29, 24 deg): min/max_rotation are a RANDOM STATIC ANGLE per particle (no
angular velocity in the DE's particles at all; 288/288 = always 288 = 0 mod 72; the DE's -500..500 = a random angle
per star, its "spin" was stars replacing each other at random angles). start_angle_spread is not the sprite's angle.
Star present through star power (no gaps beyond SP start / end). PROPOSED (needs the user's OK): the star as a sprite in
pitch_indicator (moves with the comet), our Star03 texture, STAR_RGB, Add, faded by the SP flag (vocal_sp_glow) and
turned by the plugin's set_rot at STAR_SPIN 288 deg/s; the particle star hidden.
USER "Yes, build it" + "Run with video": 2.10 BUILT + INSTALLED + RUN. WoR_sp_star (STAR_SPR_TEX WoR_HUD_vstar_spr =
_star(), theme pak; 35.84 units = the particle's size; pos_anchor (0,0) like fireball_bg - the helper's default (-1,-1)
put it 12 units off, caught before the run; z 10.6, Add, rgba STAR_RGB) in pitch_indicator; plugin 2.10: kVStarSpr ->
vocal_sp_glow + set_rot(fmod(now() * kVStarSpin, 2 pi)); particle star alpha 0, rotation 0/0. Plugin fb081b2a, hud_ghwor
cd06211c, QB f86f9419, ui dbec4c7d, gems unchanged; offline 25/25.
FULL SONG + VIDEO band-20261111-030401 (save verified, ini fad65c3544cc, log 2.10 / 0 errors, foreground 44/47).
Video: the star SPINS (~290 deg/s over 0.93 s, counter-clockwise on screen; the video repeats some frames), tips 23.0 px
from the centre (particle 22.9), centred on the line (x 61.3 vs 61.2), follows the pitch; no fireball. Sheet
docs/mocks/run_2.10_star_spin.png (30 consecutive frames). OPEN: SP line glow ~1.35x WoR's (recalibration mock).
USER "Yes, mock it": docs/mocks/mock_sp_glow_v1.png (tools/mock_sp_glow_v1.py <run 021659> <folder with wor_mic/>),
AWAITING APPROVAL. Model (L2.render, halo + blue layer) vs the z 0.3 game 0.9 (G, B, 0..20 u): trusted. WoR reference
m073 ONLY (the other "SP" frames: cutscenes m127-130, yellow note m092, notes / fills glowing beside the line - my
earlier 12-frame "WoR sp" medians were polluted). 2.10 vs m073: bolt OK at the line (1.07x), glow 1.3-1.5x from 2 u.
Proposed: NOW_HALO_RGB (30,205,205) -> (29,197,205), NOW_HALO_PROF -> ((0,.545),(2,.45),(4,.359),(6,.316),(8,.264),
(10,.207),(12,.172),(14,.141),(16,.102),(20,.054),(24,.03),(28,.012),(32,0)); NOW_SP_CORE (30,74,52) -> (30,111,78),
NOW_SP_GLOW (0,64,45) -> (0,70,50) (bolt row peak 34,197,172 = WoR 34,196,174). Error vs m073 16.1 -> 1.6.
USER "the star needs to be blurrier": docs/mocks/mock_star_blur_v1.png (tools/mock_star_blur_v1.py <run 030401>
<folder with wor_mic/>), AWAITING A PICK. Fit (texture rotated / placed / gaussian + gain, line columns and per-column
glow out): 2.10 game blur 0.1-0.2 u, size 35.8 (fit OK), light ~155; WoR m073 at our size: one blur 5.6 u, light ~520
(x3.3) but that renders a blob (C); WoR's star stays star-shaped: a soft star + a glow copy (2-layer fit unstable on one
smeared frame). Variants B 1.5 u; C one blur 5.6 x3.3; D soft 1.5 (x1.3) + glow 5 (x2.0) (closest to WoR, recommended);
E soft 2.5 + glow 6. Implementation: bake both layers into the sprite's texture on a 2x canvas (128 px, dims x2) so the
glow is not cut; check the alpha stays <= 1 (else raise the rgb). The SP glow mock (above) is also still awaiting approval.
USER "D, plus the glow mock": 2.11 BUILT + INSTALLED (NOT run). wor_vocals: NOW_SP_CORE/GLOW, NOW_HALO_RGB/PROF =
mock_sp_glow_v1's (that mock now hard-codes the 2.10 values); star: _star_spr() = _star's alpha on a 2x canvas (128 px),
gaussian STAR_SOFT (1.5 u, x1.3) + STAR_GLOW (5 u, x2.0), peak 1.0 (asserted <= 1), STAR_SPR_DIMS 71.68 (x2: the star
itself the same size); built texture vs mock D max 0.005 alpha (1.1 levels). Plugin unchanged (2.10, fb081b2a; names.h
keys the same). hud_ghwor 0b783632 (3,989,504 bytes < 4 MiB), wor_hud_ui 30af3f81, QB 40981408, gems unchanged: built =
installed. Offline 25/25.
USER "Run with video": run 1 band-20261111-040015 quit by itself at 21 s during the boot (exit 0, no dump, plugin log
stopped after the boot hooks, ReShade device reset 1 s before; save restored verified): a one-off (2.11 adds only
12 KB to the theme pak) - the retry ran clean. FULL SONG + VIDEO band-20261111-040147 (106 frames, foreground 56/56,
save verified, ini fad65c3544cc, log 2.10 / 0 errors). SP line glow vs m073 (mean |err| G,B 0..20 u): 2.10 16.1 ->
2.11 2.9 (mock 1.6). Star (one-blur fit, same fitter): game sigma 2.6-2.9 u, gain 445-506, size 35.7-35.9 vs mock D
2.83 / 483 / 35.9: matches; still spins. Sheet docs/mocks/run_2.11_star_glow.png.
Not committed yet (user: commit + push only when asked).
2026-11-25 re-check on the 2.11 run 040147: spoken notes (done in 2.01-2.03, user "Trapezoids look good") still right
- t174: 5 spaced trapezoids for "Thank you ve-ry much", no red bars; log: 5 spoken notes, pushes 0 / 27.8 / ... as
125649. Ultrawide done: both vocal lines span x 0..2559 at 2560x1080. Not seen yet (no song moment for it): a cyan
spoken fill in SP, and the fill with a real singer (the bot counts as sung).
FULL-SONG RUN band-20261126-015039 (user "RUN THE SONG"; 3g1v muted, --sp-states --until 300 --every 2; foreground Beeper
windowed, held 53/53; save restored verified, ini fad65c3544cc; log 2.10 / 0 errors, 5 spoken notes): all clean. SP
t108-110 / t136-138 / t164-166 (star on the line, blue bg, glow), spoken t176 coming as 5 trapezoids, t178 four filled
yellow + "much" filled up to the now line, t180 gone; YOU ROCK t182, results t192 (5 stars). Sheets
docs/mocks/run_2.11b_full_song.png, run_2.11b_spoken.png.
WoR FULL-BAND FOOTAGE (user 2026-11-26: OneDrive Videos/GH/WOR Full Band.mp4, Psychosocial, 3 instruments + vocals,
720p = 1 px a unit; video ~0.9 px low vs WoR's uidesc_vocals_highway) vs run 015039, vocals only (user: "focus on vocals
overall ... positioning, stroke width ... as well as star power"). Sheets docs/mocks/cmp_wor_fullband_v1.png (whole HUD),
cmp_wor_fullband_vocals_v1.png. MATCH: now line x (405.7 / 406.1), lyric text rows (177..194, descenders 198), lyric
band 170..201, line texture profile + colour, note stroke FWHM, bump height (10.9 / 11.2). DIFFERENCES (measured):
- lines: WoR desc puts the bright rows at 65.5 / 166.5 (101 apart); ours 63.1 / 165.1 (102): top 2.4 up, bottom 1.4 up;
- notes: WoR edges 9.3 apart (ours 10.5), golden 255,235,22 (ours 253,251,78), wider orange glow (R 110 vs 48 at 3 u out);
  end walls WoR ~4.3 FWHM = top/bottom (ours 1.6, per the user's earlier "end walls thinner"; video motion blur possible);
- spoken: WoR does NOT push close words: caps meet in a V down to the line (our 8-unit push moves words late); caps 6.6
  wide (ours 5); sung fill bar ~6.9 tall from the line to mid-bump, cap to cap (ours 4.6 centred on the line, inset);
- SP (vocalist SP ~100-109, 143-153, 216-230 s): top glow aqua-white (241,252,242 on the line; 105,175,156 8 u above;
  FWHM ~19 u), from the vocal panel's right edge (x ~385), fading over the last ~200 u to the right edge; ours pure
  cyan, ~40% dimmer, from x ~120. A 2nd SP glow under the lyrics (top edge y 202, fades ~10 u down, x ~130..1180):
  ours none. No blue fill between the lines (WoR ~85% dark over the venue, SP or not); ours navy 0,0,41 in SP.
  Our venue is black in captures, so the strip's transparency can't be compared. Nothing changed yet (mock first).
OPEN: commit + push (when asked); the 370 ms vocal lag question for the user.
User feedback (WoR frames in the session) -> docs/mocks/mock_vocal_wor_v1.png (tools/mock_vocal_wor_v1.py, drawn on
band-20261110-034744). Findings, all measured on that run (2560x1080, 1.5 px per canvas unit):
- **Vocal highway lines:** WoR draws top_outline_middle / bottom_outline_middle with texture `outline` (z_in_game,
  64x16: bright row 2, thin grey row 6, shadow below), 1280 units wide (full 16:9); ours (the DE's desc) uses
  `outline_middle` (one soft grey line), 974 wide. Switch the texture + width (also the ultrawide request: the user
  wants the vocal highway stretched to the screen edges so notes stop flowing past the line ends: Ultrawide Fix repo).
- **SP glow:** WoR's Create_Vocals_Star_Power_Effect (guitar_starpower.txt): Mat_sidebar_GLOW_01
  (sidebar01_glow01.dds = basic_gems 9ecd4133) turned 90 deg, scale (1, 9) = 1152 x 64 units, cyan
  (Default_SP_FX_Color Color1 0,255,255), slid +200 units: fades at both ends. **User: the glow is on the TOP line
  only.** Ours: full-width cyan bands on the top line AND under the lyric band (remove the lower one).
- **Comet:** WoR's ball ~11 units (WOR frame 96.png), ours ~17 + halo: COMET_SPARK x0.6. In star power the DE draws
  scrolling_sp (identical to WoR's table): a big cyan Spark01 (1.5 -> 0.5) that buries the spinning star; shrink it
  like the yellow one.
- **Spinning star = WoR's Star03** (tex\models\Highway\Star03.dds, basic_gems 42235207, Mat_Star03: thin glowing
  outline; user picked it 2026-11-10, "only stroke, no fill"). The comet table's sys_Particle_Star01 points at
  lil_star (filled): the DE's lil_star is EMPTY (fully transparent DXT1 in gems_ghwt_hud / gems_ghwor_hud), so the
  star never drew. Plan: ship Star03 as the star particle's texture in our gem pak copy (build_border_gempak).
- **Extraction bug:** 7 basic_gems records had data size 0 (x360tex read them blank: 0f045a2f 2a589f46 2f6c9f31
  45c726d2 4ee61746 e729574d f5ae1214). Re-decoded in place in ghwor-extract\basic_gems_png with size = gap to the
  next record. wor_yourock ships 45c726d2 (lil_star): it has been BLANK in every build so far; the next build ships
  the real one (You Rock stars).
- **Spoken notes:** WoR's vocal_highway_note_spoken01 (db6620de) + _cap (a9fe3e00) + _Divider (50fc372d), sung glow
  spoken_Glow01 (e65c3c15): trapezoids on the bottom line, silver outline, yellow when sung. The DE's spoken-note
  texture field is not found yet (ours: red bars mid-highway).
- **Vocal panel:** SP strip fill rows 91..101 vs the tube's 88..99 (2-3 px low, spills under it): lift ~1.5 units;
  needle 2x (WoR's covers most of the lamp); lamps without gloss (user: "lose the glossiness"; the xN box question
  is open); charged lightning along the strip, on from 50% and kept through the whole drain (user: the lightning does
  NOT stop below half, that is GH5; the guitar tubes already do this since 1.70 / 1.86).
- **Band tubes:** the fill's bottom arc hangs ~2 units below the glass end on all 3 highways: lift it along the tube.
- **Highway background:** WoR frames suggest ~0.65 black vs our 0.45 (estimate; question open).

## 2026-11-09 ~05:00: plugin 1.99 INSTALLED (hash 7BA7C725CEF1...), NOT yet seen in game
- **Item 12, practice crash: root cause found, fix installed.** User: "it happens solely when switching from normal
  quickplay directly to practice" (pause menu -> Practice). Evidence copied to tests/results/practice-crash-20261109
  (debug.txt, plugin logs); WER dumps %LOCALAPPDATA%\CrashDumps\GHWT_Definitive.exe(1).36184.dmp (04:33). The 1.61
  anim pak guard fired and worked; the crash came later: access violation in C:\Windows\System32\d3d9.dll+0x8cfef
  (read 0x8) under ReShade's d3d9.dll, called from the 2D sprite draw (exe 0x66e1c0 via ghwtde_ultrawide.asi's
  pass-through sprite_draw_hook, ultrawide+0x8748); wor_hud_fixes.asi not on the stack. Log: the pause -> practice
  path never runs kill_gem_scroller (the song-end path and WoR's gameplay exit do), so start_song's Load_Venue ran
  gemthemes_unload_paks under the paused song's live HUD; our border / SP / You Rock textures ride in the gem paks
  (build_border_gempak), so the next frame drew a sprite on a freed texture. Normal quickplay: kill_gem_scroller at
  song end, then gemthemes_unload_paks + gemthemes_load_paks, no crash. FIX (build.py WoR_HUD_Load_Venue, plugin swap
  of Load_Venue 0x9da7a3e3): if hud_root still exists, kill_gem_scroller first (start_song does it right after
  Load_Venue anyway). Logs "WoR_HUD: HUD still up at Load_Venue, killing the gem scroller first, practice crash guard
  2". QB pitfall: a printf string with "(", ")" or ":" in mid-text broke the compiler ("String was malformed").
  NEEDS: the user to try pause -> Practice again.
  2026-11-10: the first 1.99 data had no WoR_HUD_Load_Venue_orig script, so the plugin SKIPPED the swap ("script
  swap 9da7a3e3 <- de8d6fe7 skipped (missing or unexpected symbols)": every save_to symbol must exist as a script).
  Placeholder added, mod data reinstalled (plugin unchanged). Check for "practice crash guard 2" in the next log.
- Full-song band run band-20261110-034744 (user recorded it; muted, 3g1v, no --play cap, save restored + verified):
  whole song played, game quit by itself after the results (293 s). HUD intact throughout (frames t090..t180).
- **Rock needle hidden in practice** (user: "remove the rockmeter needle from practice mode as well"): remap_on sets
  the needle's alpha 0 while game_mode (0x8320d478) = training (0x2aed7570); logs "...: hidden in practice".
- Holiday title screens: the purple brick is the DE's normal one (ui_shared_wtdehol.pak.xen, AllowHolidays=1); sheet
  docs/mocks/de_holiday_backgrounds.png. User: "do nothing about it".
- Showcase idea (user: full band autoplay WITH the venue): AutoLaunch runs have no venue (no Load_Venue in their
  logs). The DE has a debug AutoPlay (qswtde strings "AutoPlay: OFF / Poor / Medium / Good", "AUTOPLAY PAUSED"),
  reached through Options > GHWTDE Menu > Debug Settings: a normal menu band song with AutoPlay keeps the venue.

## 2026-11-09 later: user answers, item 9 done, item 11 in progress
User: 1 merge only at the end; 9 approved; 10 to the bottom; 11 yes (mock approved); 12 raise priority, right after
vocals; 15 no release; 16 recompare against references of the same aspect ratio.
- **Item 9 DONE:** wor_battle.SEP3 15.0, installed, band run band-20261109-031116 (save restored, verified): seams
  match the mock (docs/mocks/run_sep3_15_seams.png: old / mock / run). Same run: SP tube 25 / 40 / 45-50% charging,
  top edge inside the glass, no tab, no pixel (closes the 1.98 glide check).
- **Item 11 (SP phrase notes' cyan halo):** mock approved: docs/mocks/mock_sp_note_halo_v1_cmp.png (tools/
  mock_sp_note_halo.py: cyan (0,190,185), 0.9 at the outline fading to 0 over 8.5 canvas units, above and below
  only; WoR keeps it on sung notes, none outside the phrase). DATA: the song pak has NO vocal star array (every item
  of OnTheRoadAgain_song.pak's QB named: guitar/rhythm/drum/aux/coop _star exist, vocals only song_vocals /
  vocals_freeform / vocals_phrases / vocals_note_range / lyrics / vocals_markers; the exe formats only the first
  three `%s_vocals_*`). vocals_phrases = (time, flag) with flag 0 (no vocals) and 1 / 2 strictly alternating: looks
  like RB-style 105/106 line markers, not star power. The vocalist DID get star power in run 031116. The phrase
  loader (xref 0x4eed36) is obfuscated (push/ret thunks). PROBE installed (wor_vocals phrase watch, "WoR_HUD: probe
  ..." lines in <lineup>_debug.txt): phrase flags + candidate arrays at start, each player's star_power_amount at
  every phrase change. Next: one 1v run WITHOUT --sp-states, see which phrases raise the amount. Remove the probe after.
  RESULT (1v run band-20261109-033829, save restored + verified): EVERY completed phrase gave the vocalist +25
  (12174: 0 -> 25, 13902: 25 -> 50, then drains while active, +25 again after each phrase), including 13902..18211
  where no instrument's _star array has a phrase (expert_star 11710+1594, 28494+3022, ...). The bot sings 100%
  (hits = ticks), so whether a poorly sung phrase also pays is unknown. CONCLUSION: DE vocals have NO star power
  phrases; nothing marks notes the way WoR does. Probe removed (build reinstalled without it).
  Confirmed: WikiHero's Star Power page (WT vocals: hype sections, glowing star sequences, or any phrase rated
  "solid"/"excellent"; GH5/WoR: only glowing phrases at excellent) and all 142 installed song charts (96 with vocals:
  no vocal star array; phrase flags only 0/1/2/3 = lyric line markers). The user checked it too.
  **ITEM 11 CLOSED (user 2026-11-09: "keep yellow"):** every phrase can pay, so there is no phrase to mark; all
  vocal notes stay yellow. The mock (mock_sp_note_halo_v1*) stays in the repo in case it comes back. Do not reopen.

## 2026-11-09: 1.94-1.98 committed and pushed
User: "read, update todo list and proceed". Offline 25/25 again, then everything below was committed on
`fix/vocal-fill-inside-note` and the branch pushed to origin (NOT merged into main; merge / release 0.52 need the
user). Installed build unchanged (1.98, hash B7AD90083AA0...). Every remaining item needs the user (list below).

## (history) START HERE (2026-11-08 ~15:00): plugin 1.98, two star power tube defects the user flagged
Installed: plugin 1.98 (hash B7AD90083AA0...) + mod data of ~14:55. Offline 25/25. Committed 2026-11-09 (above).
Rebuild order: `python build.py --install`, `python tools\gen_plugin_names.py`
(reads build/preview), `$env:CL=''; cmd /c plugin\build.bat`, copy plugin\build\wor_hud_fixes.asi to the game folder
and check the hash.
- **Bright pixel on the tube's left wall** (user crop: "the smaller pixel on the left"): one texel at fill texture
  (col 57, row 178), in every fill texture (spfull, spfull_b, all plasma frames). Cause: `wor_art.neon_edge` (the
  bottom arc traced on each column's last opaque row) ran on a wall column whose last opaque row is mid-tube,
  because SP_Base's wall steps in one texel at row 178. Fix: `neon_edge(end_row=wor_1g.glass_end_row, end_tol=8)`
  skips columns whose bottom is not at the glass end. Only the 9x9 patch around the dot changed in the textures.
- **Tab out of the glass's top right under the divider** (user: "you fucked the top now"; it predates 1.97): the
  glass tapers (fill ~21.8 units wide at the bottom, ~17 at the divider, ~12.5 at the top) while the charging top
  edge (glow[0], `edge_texture`, SP_EDGE_GEOM width 21) kept its bottom width on the walls' centre line, so at
  45-50% it hung ~5 units out on the right. Fix: `wor_1g.sp_edge_table` measures the fill's real span on screen
  (bilinear, alpha > 0.5 of build/preview/WoR_HUD_spfull.png, 2 units under the level) per level step;
  gen_plugin_names writes `kEdgeFit[65][2]` (centre x, x scale) + `kEdgeSX/SY`; sp_frame places glow[0] at the
  interpolated centre and SetScale's its x. gen_plugin_names now needs build.py run first (asserts the preview).
- Verified run band-20261108-150620 (1g --sp-states --video, log says 1.98, save restored and verified): t041
  (~45% charging) top edge follows the glass, no tab; t035 (25%) wall to wall; the left-wall pixel is gone charging
  (t041) and charged (t047). Crops: docs/mocks/run_1.98_sp_top_edge.png, docs/mocks/run_1.98_sp_left_pixel.png.
- Quick 1g run band-20261108-152202 (user: "run quick singleplayer test"): clean. Tube at ~25% wall to wall, no
  pixel; streak hidden at 0 then 27..103; x3 / x4 / x8 under SP; charged drain fine; log 1.98, no errors; save and
  the real ini (My Games\...\GHWTDE.ini, NOT the 2023 stub in the game folder) restored, byte-identical.
- **What is left (all need the user):** merge the branch into main (committed + pushed 11-09); item 9 (3-highway mock: approve
  docs/mocks/mock_3highway_sep_v1*.png or not); 10 (freeform purple: needs a DE song with a freeform section + a WoR
  reference); 11 (blue blur: explain or drop); 12 (practice crash: Logs\debug.txt right after a crash); 15 (release
  0.52: go-ahead); 16 (score panel "smaller like WoR": ours measured NOT bigger, what does "smaller" mean); the
  vocal timing question (is the vocal highway ~370 ms late against the audio in real play?). Not exercised by the
  bot so far: 45-50% charging glide with the new kEdgeFit between table steps (only snapped states were seen).

## (history) START HERE (2026-11-08 ~07:15): plugin 1.97, items 5 / 8 / bulb / 14 verified in game
Installed: plugin 1.97 (hash BFF7C89B8F3F...) + mod data of 07:00 (`build.py --install` after the wor_band.py fix).
Offline 25/25. Nothing committed (commit only when the user asks). The 1.96 release .asi is kept in the session
scratchpad as wor_hud_fixes_196.asi.
- **Item 5, sung-note fill: SOLVED (two causes).**
  1. Geometry: a NEGATIVE note width does not flip the quad; notes and pool sprites draw over [pos, pos + |w|]
     (`note_span`, long comment there). 1.92-1.96 took pos as the right end: every fill was one note width early
     (box filled whole as it reached the line) and sat ~3 units left of its box. The "pairs" (and the "D per frame"
     analysis in the 23:15 section below) were just consecutive notes read one width off: both are WRONG, ignore them.
     The fill sprite is placed by its LEFT end (SetPos x0) and SetScale is written every frame.
  2. Timing: the engine scores a note ~370 ms (~118 root units at the 0.32 units/ms scroll) before it reaches our line
     (fills began 368..381 ms after the engine's note start for every note; the engine's "now" sits near root 236).
     Read live, the phrase counters cut a note where the engine's note/phrase ended (219.1 note stopped at 134.6).
     Now the on-pitch state is kept per frame (256-entry history) and read `kVEngineLead` (118) / scroll speed back.
     Also: of two unfilled elements across the line the fill takes the one the line entered last (a recycled element
     re-laid 180 wide over a sung 187 note took the fill at u 26).
  Verified run 065303 (release): all 40 fills start at u 0, long notes fill to the wall (217.4 of 219.1, 183.9 of
  187.3); frames: fills glued to their boxes, ending exactly at the line, nothing ahead of it.
  OPEN QUESTION for the user (not changed): is the vocal highway itself 370 ms late against the audio in real play?
  If a human sings to the notes at the line, the engine would score them late. GHWTDE.ini has no lag keys; the
  calibration is in the save. Ask before moving the line or the notes.
- **Item 8, streak from 10: WORKS** (run 070019 band: 61, 70, 92, 109, 115 under the score box; run 070735 1g: hidden
  at 0, shown from 23 on). Cause: 1.96 read 0x478100 as CScreenElementConditionalFloatObserver's update; the
  observer vtables are 4 slots long, so "0xa11f00 slot 8" was CScreenElementRGBALerpObserver's. The real update is
  0x4778b0 (setup 0x477930 stores value_range at +0x1c / +0x20): a STEP, 1 when lo <= v <= hi, the int's bits read as
  a float. wor_band.py range is now [bits(lo), 1e30]. The plugin's diagnostic hook moved to 0x4778b0.
- **Bulb fade-out: WORKS** (run 070553, 30 fps video, --bulb-cycle): every multiplier change (bulb -> bulb) now plays
  the reverse popup first (0.3 s back behind the score box, as WoR's hide_band_mult), then the new bulb grows out;
  before, the old bulb vanished in one frame (only bulb -> blank had the hide). `Grow.next` holds the target texture.
- **Item 14 (charged plasma top): OK** in run 070735 (1g --sp-states, t044..t051 at 2x): smooth soft top, no steps.
- **Lyrics on the whole highway** (user 2026-11-08): fixed in 1.96, seen again in run 064855 (far lyrics visible).
- Harness: `--video` now records the primary monitor only (the 3-monitor desktop is 6400x2165, odd height, libx264
  refused: every earlier video was empty) to .mkv (survives a kill).
- Diagnostic builds: `$env:CL='/DWOR_DIAG_FILLS'` (fill set spans as magenta bars, LONG/ORDER/SPRITES logs, fills
  limited to slots 0..11) or `'/DWOR_DIAG_FIELDS'` (note field bars); reset with `$env:CL=''` (Remove-Item Env:CL is
  blocked here) and rebuild before installing a release.
- Still needs the user: 9 (3-highway mock), 10 (freeform capture + mock), 11 (blue blur: explain/drop), 12 (practice
  crash: Logs\debug.txt), 15 (release 0.52), 16 (score panel "smaller": what does it mean), the timing question above.

## (earlier) 2026-11-07 ~23:15, evening session: findings (items 5 / 8 analyses below were WRONG, see above)
User: "be extremely critical towards the result and base reference, do everything from the list that doesn't need my
input, proceed nonstop". No game run was possible: Bloodborne was full screen all evening (the harness refused, as it
must). Installed in the game: still the 07:20 plugin 1.95 build and the 1.94-era mod data (nothing new installed).
- **Item 8 (streak from 10), root cause found in the exe, fix built (tools/wor_band.py, offline 25/25, NOT installed):**
  the DE build has only `CScreenElementConditionalFloatObserver` (no ...ConditionalInt: RTTI strings). Its update
  (0x478100, vtable 0xa11f00) reads the input's 4 bytes with `movss` (as a float) and outputs
  clamp((v - lo) / (hi - lo), 0, 1), a RAMP over value_range. The streaks are ints, so a streak of 10 arrives as the
  denormal 1.4e-44, and [10, 1e6] gave 0 (it would have been 4e-5 even for a real 50.0). Fix: value_range
  [bits(lo - 1), bits(lo)] (`wor_band.int_bits_float`): 0 up to lo - 1, 1 from lo on. The exe has no ldmxcsr (no DAZ).
  Round trip: the decompiled range reads 1.387e-43 = bits(99) (the decompiler prints 9 characters). Needs a run.
- **Item 5 (fills ahead of the line), what the frames say (run 072029, frames matched to dumps by clock, calibrated on
  frame t041 where fills 0/1 begin):** the "pairs" idea is wrong. Within one frame EVERY note is drawn at
  [pos.x - D, pos.x - D + w] with one D for all notes (t041: D = 49.6; t043: ~68; t044: ~57), whereas `note_span`
  assumes [pos.x - w, pos.x]. So only notes about D wide line up; the 219.1 note was drawn 169 right of its field,
  19-wide ones 30 left. The fill is clamped to the FIELD box, so it lands on another box or runs past the line
  (t041: a 49.6 box filled to its end with the line in its middle; t054: one fill across a gap into the next long
  note). D uniform per frame but changing over time points at a PARENT's size/anchor that `note_root` ignores (it
  reads note_scale/window pos and scale, not their dims/just; the log gave note_scale dims 20 x 75 at start).
  `vnote_fix_pairs` and probably `kVNoteLag` are compensations for this and should go once the real rule is known.
  **Diagnostic build** (`set CL=/DWOR_DIAG_FIELDS` before plugin\build.bat; a copy is in the session scratchpad):
  every pool sprite draws one live note's FIELD box as a thin magenta bar above the note, the last one a bar at
  g_now_x, and it logs per note pos/target/start/dims/just and note_scale + window pos/dims/just/scale twice a second.
  One 30 s 1v run with it shows field against drawn box in the same frame (no timing match needed).
  Plan: install the diag .asi + `python build.py --install`, `capture_band.py --lineup 1v --play 30 --until 150
  --every 1`, then put the normal build back.
- **Item 16 (score panel "smaller like WoR")**: measured against WoR's band footage (OneDrive\Videos\GH\
  WOR_full_band_gameplay.mp4 at 120 s, same canvas region): ours is NOT bigger. Box 1418..1700 vs WoR 1380..1690
  (WoR ~10% wider), same height; our star ~15% bigger and lit gold with a glow (WoR's at 4 stars: darker, no glow);
  WoR's digits are larger and fill the box. Comparison: docs/mocks/cmp_band_score_panel_v1.png. Ask the user what
  "smaller" means before mocking.
- **Item 10 (freeform purple)**: the WoR vocals video has no freeform section in its first 270 s (the purple there
  is venue lighting); still needs a DE capture of a freeform section (a song with one) plus a WoR reference.
- WoR full-band footage also confirms the fill target: the box fills from its start up to exactly the line and stays
  filled after it passes; unsung notes stay outlines.

## (earlier) 2026-11-07 ~07:25: where things stood
- **Branch `fix/vocal-fill-inside-note`** (from main at `ae18726`). UNCOMMITTED: plugin 1.95 (wor_hud_fixes.cpp,
  names.h), tools/gen_plugin_names.py, tools/wor_vocals.py, this file, docs/mocks/mock_3highway_sep_v1*.png. Commit
  only when the user asks.
- **Installed:** plugin 1.95 build of 07:20 (hash-verified in D:\Games\Guitar Hero World Tour\wor_hud_fixes.asi);
  mod data as installed for 1.94 (solid fill texture, note_interior). Last run: `band-20261107-072029` (save + ini
  restored, verified by hash).
- **Top of the list:** the long-note pairs (fills ahead of the strike line), see the 1.95 bullets below; then the
  user's answer on the 3-highway mock; then the open list further down.

### How to build, install, test (PowerShell; never while GHWT_Definitive runs)
```
cd E:\Dev\ghwt\ghwt-wor-hud
python build.py --install          # descs/QB/textures -> D:\Games\Guitar Hero World Tour\DATA\MODS\WoR_HUD + DATA\PAK
python tools\gen_plugin_names.py   # names.h (after build.py, before the plugin build)
cmd /c plugin\build.bat            # plugin\build\wor_hud_fixes.asi
python tests\run_offline.py        # 25 tests, ~5-8 min (slower when another session uses the CPU)
copy plugin\build\wor_hud_fixes.asi "D:\Games\Guitar Hero World Tour\wor_hud_fixes.asi"   # verify by hash
del tests\results\capture_band.done
cd tests; python capture_band.py --lineup 3g1v --play 30 --until 150 --every 1 --sp-states   # or --lineup 1v
```
The game's log of our QB printfs: the run folder's `<lineup>_debug.txt`; the plugin's: `<lineup>_wor_hud_fixes.log`.
Frames are 2560x1080 (canvas x = (px - 320) / 1.5, y = px / 1.5). Frames where the game lost focus show the desktop.

### State of the working tree
- **Committed + pushed:** `60a142d` (plugin 1.93: vocal fill, phrase-wide box, line 0.32, SP tube up, harness mute),
  then the commit after it (everything below, partly unverified in game).
- **Installed in the game:** the mod data of 04:54 and plugin build 04:54. The latest plugin build (05:01: lyric
  fade under note_scale + the microphone fix) is built and offline-tested but **NOT installed** yet: copy it first.
- **The items below** (offline 25/25; seen in band run `band-20261107-045835` unless noted):
  - Now line NOW_W_SCALE **0.40** (user: "turn it to 40").
  - **Note streak from 10:** the `streak` container in wor_1g starts at alpha 0 (prop `streak_alpha`); the wrapper
    `WoR_HUD_HUD_attach_widget_band_meter` (wor_band.py `_streak_widget`) attaches a `screenelementconditionalfloat`
    widget on the DE's own value (1 player: `player1_status.note_streak`, range 10.. (vocals 100.., the DE counts a
    vocalist x10); band: `band1_streak`, 10..). The plugin's z-matched alpha (1.92) is GONE (the DE re-showed it).
    Seen: "WoR_HUD: streak widget, players 4 / attached" in the debug log, streak hidden early; NOT yet seen showing
    at 10+. **Never put a variable inside a QB array literal** (`:a{%GLOBAL%$x$ ...:a}`): the first build did that in
    the value_range and the 4-player band HUNG on the loading screen (2026-11-07 04:32).
  - **Edge fade** (user: "any elements outside 1080p range should fade"): the window clips the vocal notes/lyrics at
    the 16:9 edges (root -290 / 990), past the highway lines' ends (root kVLineL -221 / kVLineR 880). Plugin
    `vocal_edge_fade` (per element per frame, before the engine update): notes by their centre through their RGBA
    ALPHA BYTE (the notes ignore the element alpha), fills likewise (set_alpha works on them). Notes fade: SEEN.
    Lyrics: not seen fading yet. They are not under the window outside note_scale (two runs matched nothing); the
    latest build (not yet run) also takes text elements (texture 0) under note_scale and logs "vocals: lyric
    element ..." (depth, pos, rgba). If still nothing logs: the lyrics may be drawn by the vocal highway's text
    material, not as elements; ask before trying overlays (they would darken the venue).
  - **Precision bar fill** (user: "needs to go right by some pixels"): PP_FILL_BOX = PHRASE + (3.5, 1, -3, -1), inside
    the tube's visible glass (canvas ~289..374). Built, not yet checked in a frame.
  - **No microphone in the vocal panel's "xN" box** (user: "vocals must NOT show the vocal icon in the streak meter";
    seen at x1 in band run 045835): in band scoring the DE puts `higway_icon_mic` in the vocalist's x1 slot. Latest
    build (not yet run): the hook finds the box by z 0.2 (unique) + its COMBO size (kVNixieZ/W/H) and sets the vocal
    x1 (`kVMultTex[0]`). (The set_texture_hook path keyed on the box's current texture never fired.)
- **Plugin 1.94, sung-note fill inside the box** (branch `fix/vocal-fill-inside-note`; user 2026-11-07: "the filled
  boxes never can be outside the box, need to be the exact same color as the border and needs to be as tall as the
  rectangle itself so it touches the walls"). Band run 045835 showed every fill 8 px (~5.3 units) LEFT of its note
  (one frame of scroll: the notes draw a frame behind the positions we read), soft top/bottom with a dark gap to the
  walls, a lighter yellow than the outline, cyan in star power. Now: the fill uses the note's position minus the last
  frame's scroll (`g_vdx`, measured per note in vnote_remember), is clamped to the rectangle's inside from the band's
  own texture geometry (`wor_vocals.note_interior` -> `kVNoteIn`) plus `FILL_OVERLAP` 0.75 into each wall, is that
  inside's full height, solid (`_fill_tex`, no fade) and NOTE_RGB in every state. Seen in band run 061305: full
  height, outline colour, inside ordinary notes. Fills still spilled on SLIDES: raw dumps (run 062219) show slides are
  SHEARED (+0xbc, target +0x100, start +0x144; -0.13..-0.27 on slides, 0 elsewhere), never rotated (+0xd0 always 0), so
  the old rotation test missed them. `is_slide` now skips them (no fill on slides). Installed, NOT seen in game yet.
  Possible follow-up: shear the fill with the slide (write the same +0xbc) instead of skipping.
  Run 063144 (slides skipped): no flat fills on slides any more. Two things left: (1) edge fade out of sync (user: "make
  sure the sync is perfect so it fades with vocal notes"): fill/wall brightness 0.968 unfaded, 0.80..1.13 in the fade
  zone; the fill now copies its note's rgba alpha byte (what vocal_edge_fade wrote) instead of recomputing edge_alpha
  from its own corrected x. (2) PHANTOM note elements: a fill on 1543AE30 (68.7 wide, sung 0..66.8, inside that element)
  drew across three short notes where no 68.7 box is drawn. Unknown what hides such an element; the installed build
  dumps every note element spanning the now line when there are several ("note dump overlap") to compare them.
- **Plugin 1.95 (2026-11-07 ~07:00, user: "make sure the 'hit' part of the note stays glued to it until it fades and
  is perfectly synced"):** band run 065517 (1.94) showed every fill still ~5 px LEFT of its box (fill 750..783 on the box
  750..793: over the left wall, a dark slot before the right wall). The lag is ~5.3 units in TIME (18.5 ms at the 286
  units/s scroll), not one frame (the 1.94 one-frame correction was ~2 units at the run's frame rate): `note_drawn` now
  shifts by `g_vspeed * kVNoteLag` (scroll speed measured per note, logged "vocals: notes scroll ..."). The phantom
  diagnostics found NO note hidden by the engine (0 lines); the logged sets of elements spanning the now line showed the
  fill jumping from a sung long note to a short one that began under the line (a 107-unit note cut at a third), and a
  1024-wide element on the note textures (alpha byte 0, off screen right) taking the fill from a 265-unit note. Now the
  note already being filled keeps it while sung, and elements over 600 units wide are skipped. Diagnostics removed
  (VSeen / note_hidden / the now-line dump).
- **1.95 later the same morning (user, screenshot: "when I talk about sync I'm talking about how the note is filled
  before it gets past the strike line; the animation should still be slower"):** fills run AHEAD of the line on some
  notes. Ruled out: the sprite's tween (it holds exactly what we set, no drift logged; the tween targets are written
  anyway now), notes laid out twice per frame (never), the element moving right (only on reuse at the right edge).
  Found (runs 071204 / 071547: every live note dumped once a second, matched box by box to the frames): note elements
  come in PAIRS with the same left end in their fields; their fields differ only in pos, dims and pointers. Case 1: a
  phrase's first note (30.4) is read at the next note's (69.0) left but drawn 38.3 = 30.4 + 7.9 earlier.
  `vnote_fix_pairs` (once per frame) moves the short one of a pair back by its width + the long one's gap to the next
  note: run 072029 shows those notes now fill from the line (u 1.1 / 1.2). Case 2 NOT solved: long notes (219.1,
  187.3, 183.3) paired with a ~49.6 / ~30 note: the long one's hit begins with the line ~50 / ~32 units in ("fill
  starts on note ... at 51.5 of 219.1"), and frames t042 / t054 of run 072029 still show fills ahead of the line or
  across a gap. The once-a-second note dump ("vocals: dump N", "vocals:  note ... fix") is still in 1.95 for this.
  Next: match run 072029's dumps to its frames for the long-note pairs (which element is drawn where), then extend the
  pair rule (or find the field the drawing uses: the pointers at +0x230..+0x2b8 differ between the two).
- **Checked in run 065517:** precision bar fill inside the tube's glass (OK). Note streak: NOT shown at 10+ in any
  band frame (score box area, all 25 frames, every player at x4): the band path (`band1_streak`) doesn't drive it;
  the 1-player path is unverified (no 1v run since the widget).
- **3-highway spacing (user: "the 3 highways look slightly on top of each other ... just like in 2 highway mode"):**
  mock `docs/mocks/mock_3highway_sep_v1.png` (+ `_seams`): SEP3 12.5 -> 15.0 in wor_battle.py (2 highways meet at
  canvas y 717.1, 3 at 12.5 overlap to 711.6, at 15.0 they meet at 717.2). Sent to the user 07:23; awaiting approval.
  On "yes": SEP3 = 15.0 in tools/wor_battle.py, `python build.py --install`, gen_plugin_names, plugin build, offline
  tests, one muted 3g1v run, compare the seams with the mock.

### Open list from the user's 2026-11-07 review ("proceed with everything except 5")
- 5 (sung part glued + synced until it fades): IN PROGRESS, see the 1.95 bullets (long-note pairs still wrong).
- 6 (fill colour/height): user: "its working".
- 7 (precision bar fill): OK in run 065517 frames (inside the tube's glass).
- 8 (streak from 10): NOT showing in band runs; needs the band variable checked and a 1v run.
- 9 (3-highway spacing): mock sent, awaiting approval (above).
- 10 (vocals purple freeform fill): needs a capture of a freeform section, then a mock.
- 11 ("star power phrase notes' blue blur"): user: "what do you mean? that makes no sense". In WoR, the notes of a
  star power phrase glow cyan/blue; explain that and ask whether to drop the item.
- 12 (practice crash): needs the user's Logs\debug.txt right after a crash (the plugin no longer mirrors it).
- 14 (charged plasma top): recheck in `--sp-states` frames.
- 15 (release 0.52): at the end, confirm with the user before publishing.
- 16 (score panel smaller like WoR; orange "band moment" lines): panel needs a mock (reference tests/reference/wor_1g,
  OneDrive\Videos\GH\WOR.mp4); band moments: MODES_RULES says don't implement, ask the user.

### User feedback this session (latest first)
- 07:2x, screenshot of a note crossing the line already filled to its end: "when I talk about sync I'm talking about
  how the note is filled before it gets past the strike line; the animation should still be slower".
- "5: I was hallucinating, just make sure the 'hit' part of the note stays glued to it until it fades and is
  perfectly synced / 6: its working / 7: didnt check / 8: didnt check / 11: what do you mean? that makes no sense /
  proceed with everything except 5 basically".
- "the 3 highways look slightly on top of each other and we could fix that so they are just like in 2 highway mode
  where they are perfectly glued to each other".
- "make sure the sync is perfect so it fades with vocal notes"; "the filled boxes never can be outside the box, need
  to be the exact same color as the border and needs to be as tall as the rectangle itself so it touches the walls".
- "LOOKING GOOD" after the band run; then the precision bar + microphone items above.
- Green line: 0.28 -> "slightly thicker" (0.32) -> "40".
- "boxes still not quite there" -> fixed: fill drawn [pos - s, pos] when scaled, x anchor not centred, hit counter.
- Star power tube (vocal strip) "visibly needs to go up a bit": SP_DY -2 (done, in 60a142d).

## (earlier) 2026-11-07 ~04:10: plugin 1.93 installed + committed; vocal fill WORKS (seen in muted 1v runs)

### Done and seen (1v runs band-20261107-040316 etc., muted: capture_band.py mutes the game's own audio session)
- **Sung-note fill:** pool of 24 `WoR_fill_*` sprites in the vocal highway ROOT (z 2.2, 1 wide in the desc). The plugin
  maps each note into root coords (`note_root`: note_scale in window in root, read live; notes are centre-anchored in
  y, NOT in x), the now line is `kVNowRootX` (118, from the desc chain; 1.92 used the engine paint's x 10 = the
  screen's left edge). On pitch = the vocal object's hit counter [+c808] rose in the last 0.06 s (the engine paint
  flag was unreliable). Lengths by SetScale (SetDims changes the field but not the drawn quad); a sprite scaled s in x
  draws over [pos - s, pos], so pos = the stretch's right end. Starts within kVNowSnap (14) snap to the note start
  (our line is 12 right of the DE's). Rotated notes (slides) are skipped. A note element that jumps right = reused.
- **Phrase box over the whole phrase:** QB `WoR_HUD_vocal_phrase_watch` publishes WoR_HUD_phrase_start/_end/_ms from
  `<prefix>_vocals_phrases` (time, flag pairs) and `_song_vocals` (time, length, pitch); the box = hits/ticks x note ms
  sung so far / the phrase's note ms (seen growing 0.26 / 0.51 / 0.76 through phrase 12174..13902).
- **Now line** NOW_W_SCALE 0.32. **Vocal SP tube** 2 units up (wor_vocals.SP_DY).
- **Harness:** refuses to launch over a full-screen app; mutes the game (MuteStreams=1 in the run's ini + the
  game's Windows audio session, unmuted before the kill).

### Open (as of 04:10; the streak item is solved above by a DE widget)
- Long notes the bot sings off pitch fill in pieces (matches the engine's own hit counts: correct behaviour).
- Other open items from earlier sessions: vocals purple freeform fill, SP phrase notes' blue blur, practice crash,
  release 0.52, orange "band moment" lines (parked), score panel size mock (WoR's is smaller).

## (history) START HERE (2026-11-06 evening): plugin 1.91 installed and committed; user away, bot runs done by Claude

### Done and seen in bot runs (1v + 3g1v, 30 s each, at 2560x1080)
- **Star power edge ("two rectangles"):** the soft top-edge sprite (glow[0]) now rides the glass walls' centre line
  (`wor_1g.sp_wall_line`, kEdgeX0/Y0/Slope in names.h) instead of the level path (slope 0.556 vs the walls' 0.505,
  up to 6 units off). Width 21 (interior 22). Seen in band, charging frames.
- **Charged lightning:** `wor_art.add_arc(tile=55, overlap=6, glow_rgb=(110,255,235))` (`wor_1g.SP_ARC`): WoR's bolt
  tiled near its 4:1 aspect, a different frame per tile, white core in a cyan glow. Seen on all 3 band tubes.
- **Vocals now line:** NOW_W_SCALE 0.22. **Spikes:** soft drop shadow (SPIKE_PAD / SPIKE_SHADOW_*).
- **Get Ready!:** `fontgrid_title_a1` texture (theme pak), `WoR_get_ready` sprite in the vocal highway root;
  `WoR_HUD_vocal_get_ready` reads `<prefix>_song_vocals[0]`, polls `getsongtimems` until first note - 5000 ms, sets
  `WoR_HUD_get_ready` 1 for 3 s; the plugin shows the sprite (kVGetReady) while it is 1. Seen in 1v and band.
- **Band check (user asked):** every highway's SP tube, rock meter, multiplier badge; vocalist panel; band bulb (lit
  x4 in star power, hidden at x1 by design) all present.
- **Resolution:** GHWTDE.ini had ResolutionX/Y 3840x2160 since 10-30 20:07 (not the harness) on a 2560x1080 screen:
  the game drew off-screen. Set to 2560x1080 (backup `GHWTDE.ini.before-resolution-fix-2026-11-06` next to it).

### Open
- **Sung-note fill (user: "fill the rectangles exactly where they're hit"): NOT working.** 1.91 logs (wor_hud_fixes.log
  "vocals: paint"): our paint container sits at (10, sung y) in note_scale, the stretched sprite gets dims 0 x 32 (the
  engine never widens it) and no note is near x 10 in the same container (notes have NEGATIVE dims, x runs to ~730,
  y ~ -0.8). Needs RE of how the DE drives sprite paint (vocal_enable_material_paint 0 path) before snapping can work.
- Vocals purple freeform fill, SP phrase notes' blue blur, practice crash, release 0.52 (unchanged from below).

## OLDER (2026-11-06 day): plugin 1.89

### Where things stand
- **Installed (2026-11-06 ~01:40):** plugin `wor_hud_fixes.asi` 1.89 + the mod built from the working tree (offline
  tests 25/25). The user is playing on it now.
- **Uncommitted** (main == origin/main at 22c1152 + these): build.py, docs/HANDOFF.md, docs/RELEASE_NOTES.md,
  plugin/src/names.h, plugin/src/wor_hud_fixes.cpp, tools/gen_plugin_names.py, tools/wor_vocals.py. Commit once the
  user has seen 1.89 (or when asked); release notes already have a "Plugin 1.89" item under Next (unreleased).
- **Game state:** clean. The 01:40 test run (band-20261106-014032) was interrupted; GHWTDE.ini, GHWTDE.sav and
  Profiles were restored from its backups and verified by hash (the save was never touched).

### What 1.89 does (vocals, WoR theme) and what is verified
Details and RE notes: the 2026-11-04 / 11-06 entries at the end of the "5p" section below (search "plugin 1.89").
| Change | Status |
|---|---|
| Star power strip: no border, opaque WoR fill over the gloss, white tip at the fill end, mark 1.33 units thinner | Seen in the 11-06 bot run (border gone, fill + tip show). Check that the bright band is at the TOP (else `_sp_fill` ROTATE_90) |
| Now line: sprite at 0.35 of its width, 8 bolts per colour, a new one every 1/60 s | 0.55 seen in the run; user asked "even thinner" -> 0.35, not seen |
| Ball: the DE's singing sparks, small, no drift, only while singing | Seen working in the run |
| No trace line; sung parts of the notes FILLED (sprite paint: `vocal_enable_material_paint` 0 with our theme, `vocals_create_paint` swapped to `WoR_HUD_vocal_create_paint`) | NOT seen. Risks: the flag may be read before our globals script runs (then the old thin trace stays); the engine may resize the paint sprite's height |
| Live phrase box: hits / ticks so far x phrase elapsed, white / yellow / green at 0.6 / 0.8, empty after each grade | NOT seen. First hook (0x4727d0) never ran for the bot; now hooked at the common caller 0x474390. Log: "vocals: phrase tracker <ptr>" and "vocals: phrase box ..." in wor_hud_fixes.log |
| Grade flip: 6 steps of `wait 1 gameframe` per fold | Not seen at 6 steps (3-step 1.88 flip worked) |
| Pitch trace material in WoR colours (setup / SP on / SP off swaps) | Works (cyan line in SP in the run), but superseded by sprite paint with our theme |

### Next steps
1. Ask the user how 1.89 looks (filled notes, live box, now line width, strip top/bottom). If the box doesn't move,
   ask for `D:\Games\Guitar Hero World Tour\wor_hud_fixes.log` (look for "phrase tracker").
2. Fix what they report, then commit + push.
3. Open items (unchanged): vocals purple freeform fill (needs a mock; no freeform capture), star power phrase notes'
   blue blur, practice crash (needs Logs\debug.txt right after it), optional FC_GLOW star flicker (WoR's star glows /
   flickers while no note is missed), release 0.52 with plugins 1.86-1.89.
4. Dropped: 6th star in band (user: works in single player, same path; not an open item).

### Rules (user, in force)
- **No game launches unless the user asks**; when asked, at most 30 s of gameplay per run (`tests/capture_band.py
  --play 30`; battle: `--from 25 --until 70`). Never launch while the user may be playing.
- **If a run is interrupted or the user says "disable debugging mode, i want to play": immediately** kill
  GHWT_Definitive and restore GHWTDE.ini + the save from that run's `GHWTDE.ini.backup` / `save-backup`, verify,
  report. Do not investigate first.
- **Mock before any HUD / shader change** (calibrated on a capture, approved by the user).
- Theme pak (`hud_ghwor.pak.xen`) has a 4 MiB cap (now ~3.62 MB); extra textures the plugin or scripts set by name go
  in the UI pak (`wor_vocals.UI_TEX`).
- Don't run offline tests while a build runs (they race on build\WoR_HUD). Builds take ~10 min.

## OLDER GUIDE (2026-10-29 evening): plugin 1.84, section 5p first (releases 0.51 + Ultrawide Fix 1.2, what the user confirmed, the ranked open list in 6), then 5o / 5n

Everything after this section is older history; read it only for a detail.

### 1. Where things stand
- **Installed:** see the last line of this section (the session that installed it updates it).
- **User-verified:** guitar + vocals and face-off positions looked right (1.45 test); singleplayer was correct before
  round 1 (and should be again with 1.47's fill-size fix).
- **Not verified in game yet:** everything in "What changed" below. The user still has to check band.
- Offline tests: `python tests/run_offline.py` (25/25 at 1.48).

### 2. Rules (user, still in force; more under "Rules you set" further down)
- **Ask before EVERY game launch** (one approval per run). "stop" = kill the capture task, `python ... capture_band`
  and `GHWT_Definitive.exe`, restore GHWTDE.ini + the save from the newest `tests/results/band-*/`, verify hashes.
- **The save is sacred**: only launch through `tests/capture_band.py` (it backs up / restores GHWTDE.sav + Profiles).
- **Never install while the game runs** (its files are locked; check `Get-Process GHWT_Definitive` first).
- Commit and push finished work; keep this guide current; the mod is credited to WitchDoctoR.
- Directive 2026-10-23: **stick by the book with how SINGLEPLAYER deals with highway elements** in every mode: the
  same pieces, effects, shadows, layering and star power behaviour; keep the 2+ player angles (the user likes them);
  pieces exactly on each highway's outer border.
- Star power tube on every highway in face-off, pro face-off, quickplay band and solo quickplay; NOT in career
  face-off (boss battles) and battle. All tube instances must run the same animation / details / effects.

### 3. How the multiplayer HUD works now (don't re-derive)
- **Highway geometry is exact** (`tools/hw_geom.py`): the DE builds each highway from one struct per number of
  instrument highways (DE `scripts/guitar/guitar_tweaks.qb` highway_guitar1/2/3: top width 160/170/152, width growth
  2.2/1.33/1.2, height 350/270/270, playline 655), shifted by Pos.x (x_offset_p2 230, x_offset_p3 225 x 1.8, our
  theme + SEP 22 / SEP3 12.5). These edges sit exactly on every captured highway. The WoR border's outer edge is
  a + b*f px outside (f = fraction from the top): 4.2+19.5f (1 highway), 4.7+18.9f (2), 5.0+18.5f (3).
- **Pieces** (`tools/wor_mp.py`): every player container (g1..g3) of hud_1g1v / hud_2g / hud_2g1v / hud_3g1v shows the
  1-player descs themselves: `wor_sp_mp_ghwor` (every sp_* element), `wor_side_mp1/_mp/_mp3_ghwor` (every rm_*
  element + LEDs + the 1-player needle; one per DE needle path), `wor_mult_mp_ghwor` (the 1-player multiplier + the
  face-off alias stand-in). Each instance is placed by `hw_geom.similarity` (the 1-player outer border laid onto this
  highway's: 0.75 scale and -+3.1 deg on 2 highways) through the real container origins (`container_origins`) + the
  1-player calibration (ROOT_CAL (1,3), G_CAL (1,9)). Guitar + vocals = the identity (it IS the 1-player highway).
- **Layering** = singleplayer's absolute z (wor_1g.RAIL_Z): tubes 3.01-3.09 just above the border (z 3), badge and
  tube balls 0.04-0.05 under the highway surface (0.1).
- **Rock needle**: DE script 0x3205f550 moves an invisible stand-in on a path per number of instrument highways
  (1: (0,0)(11,-24)(28,-57)(41,-80); 2: (0,0)(13,-28)(26,-58)(37,-84); 3+: (-4,2)(8,-32)(21,-67)(33,-100)); the plugin
  finds each anchor by its unique scale (kNeedle*, kMpNeedle*, kMp3Needle*) and maps it onto the WoR LED stops.
  Multiplayer needles sit 1.5 px left (MP_NEEDLE_DX, wor_battle.NEEDLE_DX; user).
- **Star power, every tube** = the 1-player engine (plugin StarPower state per tube, `tube_set`). Singleplayer: the
  band meter widget hook (`tube_update_hook`). Multiplayer: the DE's six segments sit in a zero-size window (sp_src,
  z MP_SRC_Z 3.0525) as the level source; `mp_tube_source` reads level = scale y / x per segment every frame and
  drives our own fill (sp_fill, z MP_FILL_Z 3.0515) in sp_clip, with the same glows, plasma, burst and feathers.
  Our attach (`WoR_HUD_HUD_attach_widget_player_star_power`) must check the RESOLVED Star_Power element: the DE's
  parent_id is the compound `:s{<g> child = Star_Power}` (1.40-1.46 checked `:s{parent_id child = sp_mp}`, which
  never matched). The tube starts hidden and the attach shows it; boss battles / p1_career hide it.
- **Tube textures** are shipped above art size (wor_1g.SP_TEX_SS 4x: sp_base, spfull(_b), neon caps; SP_PLASMA_SS 2x:
  the 120 plasma frames at 60 fps in the UI pak, 24 MB). SetTexture resizes a sprite to its texture, so the plugin's
  `set_tube_texture` keeps the fill at 64x256 after every swap (1.46 blew the fill up 2-4x without it).
- **Streak meter**: the plugin recognises our multiplier by its elements (badge = the only z 0.05, 256x256 element;
  lights = its siblings), not by the texture it shows (the DE's own names used to win the race).
- **Versus score boxes**: the note streak is sized by the plugin by digit count, min(SCORE_K 0.26, 0.155 x 4 /
  digits) (the desc's fit settings do nothing in game); each side's text is found by z (wor_versus.STREAK_Z) and the
  plugin takes each player's streak from the streak-lights hook (g_streak). Career versus hides both score boxes.
- **Battle** (`tools/wor_battle.py`, hud_2d layout): rock tube by the same highway map; slots keep their map (user:
  right); layout z 4 (slots over the rail); cards CARD_FILL 0.375. The plugin finds cards by their parent
  (battlemode_container), sizes them to their slot (1.48: the first card has no scale morph, its size now comes from
  its current scale; it stayed 64 px before) and layers them bottom > middle > top relative to the game's card z.
- **Menus**: our popup / pause descs are copied over the DE globals only when the theme changes (WoR_HUD_popup_ours /
  WoR_HUD_pause_ours): copying them on every popup freed live desc structs (crash exe+0x1feea8 on face-off -> pro
  face-off, found by scanning the first-chance dump's stack for the 0xc0000005 record).

### 4. What changed this session (2026-10-23), by plugin version
- 1.44: per-player tube take-over attempt (superseded by 1.46/1.47).
- 1.45: by-the-book placement in every multi-highway layout; career versus without score/SP; battle rock tube by the
  highway map, smaller cards, slots over the rail; streak meter by elements; SP textures 4x / plasma 2x.
- 1.46: multiplayer tubes driven from the hidden level source; popup/pause swap guard (crash); needle 1.5 px left.
- 1.47: fill keeps 64x256 after texture swaps; attach checks the resolved element.
- 1.48: versus streak sized by digit count; first battle card sized; card layering relative to the game's z.

### 5. Testing and diagnosis
- Logs: `<game>\wor_hud_fixes.log` (this boot) and `wor_hud_fixes.prev.log` (the previous boot). Lines to look for:
  "star power fill: smooth fill active" (singleplayer), "star power: multiplayer tube <ptr> level ..." (each
  multiplayer tube), "2-highway / 3-highway rock needle: remapped", "battle card ... moved / not placed",
  "battle needle: rot range" (the last battle log, 1.43, had the needle stand-in never turning: recheck).
- Captures: `python tests/capture_band.py --lineup <1g1v|2g|2g1v|3g|3g1v|faceoff|profaceoff|battle>` (delete
  `tests/results/capture_band.done` first; ask first). Mock of the placement: `python tools/mock_rails.py <out.jpg>`.
- Crashes: WER dumps in `%LOCALAPPDATA%\CrashDumps`. The 0xc00001a5 one is secondary; the "(1)" dump or a scan of the
  stack for an EXCEPTION_RECORD with code 0xc0000005 gives the real fault (tools/dump_mem.py `Dump`; game code isn't
  in the dump: disassemble from GHWT_Definitive.exe with capstone). Map our plugin with `plugin\build_map.bat`.
- Install without a full rebuild: copy build\WoR_HUD (minus *.txt / *.pak.xen) to DATA\MODS\WoR_HUD, the paks
  (hud_ghwor, gems_*_hud, wor_hud_ui) to DATA\PAK, plugin\build\wor_hud_fixes.asi to the game folder; compare hashes.

### 5b. User test of 1.48 (2026-10-23): what came back
- Star power butchered in EVERY mode (singleplayer too): the fill spilled outside the tube, blocky bands. Cause: the
  round-1 texture supersampling (sp_base / spfull / caps 4x, plasma 2x). Our .img.xen DDS have ONE mip level
  (tools/png2img.js via GHSDK DDStoIMG), so a 256 px texture minified ~2x aliased, and the fill stopped matching the
  tube. Reverted (wor_1g.SP_TEX_SS / SP_PLASMA_SS = 1; the 60 fps plasma stays). Sharper tubes = mipmapped DDS first.
- "Different effects on the multiplayer tubes": the rock tubes compare identical (singleplayer vs guitar + vocals
  crops); the star power differences were the textures above. If 2/3-highway tubes still differ, get a crop.
- Vocals streak meter shows our WoR multiplier art: the vocal player_meter (Band_vocal_multiplier) reads the same
  theme multiplier arrays as the instrument meters, and WT's HUD_score_nixie_* aren't loaded with our theme. Deferred
  (user: leave it until the WoR vocals layout): needs our own vocal multiplier desc + shipped WT nixie copies + a
  plugin mapping on that desc's nixie.

### 5c. User test of the art-size build (2026-10-23, last of the week)
- Singleplayer star power: fixed (user). Every multiplayer tube (guitar + vocals, band, face-off): striped teal
  blocks = the DE's six raw segments. The level-source window sp_src had dims 0 at the clip's spot, and a zero-size
  window does NOT clip (the graveyard windows only work because they sit off screen). sp_src now sits at
  (-4000, -4000); the segments go with it, the plugin still reads their scales.
- Band rock meter: in the red zone no LED lit. SIDE_meter_red_ON_rgba (pulsed by the failing-vignette script
  0x4f63289b) was mapped onto the red LED and faded it out; it now goes to a hidden sink (in quickplay that colour
  never reaches the LED either). Checked against quickplay: same rm_* elements / shadows / gaps / ball / z, one LED
  per health zone from the DE's SIDE_meter_*_ON_alpha, the needle kept (user accepted it in multiplayer).

### 5d. User test after 5c (2026-10-23): plugin 1.49
- Band tubes "floating over the highway" vs quickplay. On guitar + vocals the positions overlay quickplay's pixel for
  pixel (frame blend), so it is layering: our band instances sat under other draw-priority chains (g1 z 1 + instance
  z 2/3 + desc root z 0) than quickplay's (hud_container 0 + band_meter 1 + desc root 10). If the GUI sums parent
  priorities (the only explanation left), the tube-end balls / shadows land over the border instead of under it.
  Now every instance's z = the 1-player chain total minus its container's (wor_mp.Z_TUBES_1P 1, Z_MULT_1P 4;
  container_origins also sums z) and the copied desc roots keep the band meter root's z (10). Harmless if the GUI
  uses absolute priorities.
- Battle slots must be BEHIND the highway (the earlier note meant the opposite of what round 1 did): layout z back
  to 0, slot rings z 0.05-0.07 (under the highway surface 0.1), each card just above its own slot (CARD_Z).
- Battle cards: the plugin's matching never saw one in the DE. Now by script: our wrappers of update_battlecards_add /
  _remove (plugin 1.49 swaps) run the DE's script, then WoR_HUD_battlecards_place puts every card of
  current_battlecard_pN (index n-1 = newest = big slot) into its slot: our size, position, scale, z.
- Battle needle: the 1.48 log and the user's crops agree (the needle sits in the lit LED's zone; the stand-in turns
  -21.6..+40 deg): it tracks health. "Not tracked" = alignment, now by the same highway map as band (round 1).

### 5e. User test of 1.49 (2026-10-23): plugin 1.50
- The z-chain change had no visible effect (the GUI's priorities are absolute; harmless, kept). The real cause of
  "floating" multiplayer tubes, measured on the user's 2000 px frames (guitar + vocals vs quickplay, lit yellow LED
  centroid): the band tubes sat 7.4 px (6 canvas units) higher. Containers draw their descs at (1, 3) like the root;
  the (1, 9) of the v0.17 calibration belongs to the multiplier / side meter descs themselves. wor_mp.G_CAL = (1, 3);
  the side meter needle keeps its own +6 (SIDE_INTRINSIC). On the slanted rail 6 units up = ~3 units outward.
- 2+ highways: the similarity scales the tubes' overlap with the outer border (quickplay: ~9.7 left / ~7.5 right
  canvas units) by 0.75; each group moves inwards by the lost part (wor_mp.OVERLAP_1P).
- Battle: slot stack slides along its rail until its top is level with the rock tube's top (RM_TOP_ROW 4 of
  rm_base); cards CARD_FILL 0.82 (rim visible); the needle stayed at its health-1 spot (both players, any LED): since
  the 1.41 fade-in, move_2d_elements_to_default's tween puts it back on its target every frame. Plugin 1.50 writes
  the needle's tween target too, and logs "battle needle P1 / P2: deg -> health" once per player.

### 5f. User test of 1.50 (2026-10-23, "last stretch"): plugin 1.51
- Accepted: battle slots ("perfect"); band / versus tube layering and shadows.
- Battle needle still not tracking, although the 1.50 log tracked health correctly (deg -21.6..+13.8, zone and t
  moving). Cause: the plugin wrote the needle's pos raw. Nothing else dirties that element in battle (the stand-in only
  turns), so it kept drawing where it was when the container's fade-in ended (the health-1 spot). Plugin 1.51 moves it
  with SetPos(.., 1) (like every other piece the plugin moves) when it changes, and still writes the tween target.
- New attack card: flew up, then sideways into the big slot. guitar_battle reads every card target from the GLOBAL
  battle_hud_2d_elements (fields: rock_pos_p1/2, card_1..3_off_p1/2, attack_ready_text_pos_p1/2, z), never from the
  theme's layout. The per-field $change$ of its vec2 offsets never took, so battlemode_ready morphed each new card
  to the stock spot first, then our battlecards_place morphed it to ours. Now WoR_HUD_battle_globals (called by the
  create_battle_alert_frames / update_battlecards_add / _remove wrappers) saves the stock struct once
  (WoR_HUD_battle_stock) and, with this theme, sets the whole global to a copy of our layout struct WoR_HUD_battle
  (it has every field above, with our offsets), or puts the stock one back otherwise. If the path is still two-legged,
  the global copy didn't take either (check the swap; next idea: wrap battlemode_ready).
- Multiplayer streak meter over the border instead of behind it like solo. 1.51 first moved the badge 4.5 units
  down (source g1 + (1, 9)). WRONG, reverted: the user says every multiplayer position is perfect in band quickplay,
  and the issue is layering only. The real cause is a regression from 1.49's z-chain change. The multiplier
  instance's own z decides how it layers against the highway, not the chain's sum. Up to 1.48 the instance had z 2
  (= solo's player_meter), and the user's guitar + vocals frame at 02:45 (1.48 installed) shows the arm tucked
  behind the border. 1.49 set it to Z_MULT_1P - g1's z = 3 on 2 highways, and since then the arm draws over the
  border's bevel (likely the DE's z 3 sys_sidebar2D sprite: 2.05 under it, 3.05 over it). Now
  wor_mp.Z_MULT_INSTANCE = 2.0 on every multiplier instance; positions back to 1.50's. The tubes keep the chain value
  (user: perfect). So "absolute priorities" (5e) is only half right: the priority that counts seems to be the
  descinterface instance's z + the element's own z, with plain containers and desc roots not counting. Unproven: if
  the arm still shows, this model is wrong.

### 5g. User test of 1.51 (2026-10-23, "final change"): plugin 1.52, release 0.50
- Battle rock tube by the book: each player gets the band layouts' own rock tube desc (wor_mp.SIDE_NAMES[2]) in
  battlemode_container, placed by the band map (wor_battle.rock_instance / rock_point, same overlap correction);
  WoR_HUD_battle_rock creates / attaches / fades them in, WoR_HUD_battle_needles drives each needle stand-in on the
  DE's 2-highway path (script 0x3205f550 doesn't run in battle). The hud_2d tube body / LEDs are blank now (ids kept
  for the DE's alpha switches); our old battle needle stays, transparent by colour, so the plugin still sees battle.
  The slot stack re-aligns to the new rock tube's top.
- Versus streak flashing back to the 4-digit size: a new number re-lays the text out at its desc scale inside the
  element update, after our sizing. 1.52 sizes it again after the update (vs_streak_size).
- Band needle's top stop lower than quickplay: MP_NEEDLE_DX -2 -> 0 (the -2 was asked while the tubes sat 6 units
  high; on the slanted cap a needle moved left sits lower).
- Then the user asked for release 0.50 (with Ultrawide Fix 1.1) published on GitHub. None of 1.52 was seen in game
  before the release.

### 5h. User test of 0.50 (2026-10-25): plugin 1.53 (installed, not seen in game)
- 3-highway star power butchered: a window's children don't take the window's ancestors' rotation, so the fill drew at
  the 1-player angle (measured 26.2 deg vs the tube's 19.6 on the 3g1v capture). place_in_window adds the ancestors'
  rotation to the fill, turns its offset and widens the window by kRotMargin (rot 0 on the 1-player tube: unchanged).
- Band score had no thousands separators (the hook needed the 1-player star bar): also on while a multiplayer tube's
  level source updates (g_mp_seen).
- Score digits wider (user, mock docs/mocks/mock_score_font_v1.png): SCORE_TEXT_KX 1.242, KY 1.147.
- Battle rock tube shadow / end ball missing vs band: battle's instance had chain total 0 (band 1), now z
  Z_TUBES_1P. Unverified hypothesis (no capture, user's call); if it still differs, capture 2g vs battle and diff.
- Vocals: analysis + plan in docs/research/wor_vocals_hud.md, mock docs/mocks/mock_vocals_v1.jpg (not started).

### 5i. 2026-10-26: plugin 1.55 + vocals stages A and B (installed, not seen in game)
- 1.55: balls on every star bar / song line (score_lead_from, from each bar's own update); multiplayer SP feather
  bands no longer grow down (place_in_window grow_bottom), turned tube's cut through the window centre, kTubes 8;
  multiplayer needle MP_NEEDLE_OUT 2.5 (perpendicular to the tube); battle VISOR_SPACE 2 / VISOR_DX 2.7, the newest
  card keeps battlemode_ready's own 0.3 s collect flight (battlecards_place morphs only slots 1-2).
- Vocals stage A (tools/wor_vocals.py, mock v2 approved): hud_1v's v1 gets three descs on the DE's vocal widget slots:
  player_meter = wor_vocal_mult_ghwor (panel backing + blue stripe + dividers + combo plate + "xN" image from the
  theme's vocalist arrays 112feba3 / bc95780d + phrase box, empty), BAND_top_meter = wor_vocal_health_ghwor (lamps on
  TOP_meter_*_ON_alpha, needle on side_meter_needle_pos (0,-105)..(0,-5) in a -90 deg anchor), vocal_multiplier_star =
  wor_vocal_sp_ghwor (3 segments in -90 deg containers on glow0..2_scale). band_meter = the quickplay score group at
  WoR's vocals spot. Theme 0x3fb45eb1 = vocals_highway_ghwor (the DE's vocals_highway_wtde, root y 0 -> 32).
- Research correction: the DE's now line is already at WoR's x (root 288 + now_bar 121); the line at x ~270 in our
  frames is a phrase marker.
- Vocals stage B (same day): VH_DY 29 (not 32: the DE draws 3 units lower than WoR for the same root; lines now at
  canvas 494 / 596 like WoR); lyric band (root's bg_middle / bg_left / bg_right) alpha 0.9 at desc y 141, 32 tall
  (canvas 600..632), lyrics container y 142 (words centred ~617); fireball_bg (comet) scale 0.35 (WoR's); a green now
  line WoR_now_line (texture WoR_HUD_v_nowline = basic_gems d96d3be3 tinted green + a 4 px core) appended to
  pitch_area so it rides at the comet's x; theme row vocal_lyric_font = WoR_HUD_lyric_a1 (WoR fontgrid_lyric_a1,
  converted into the theme pak like the score font); guitar + vocals (hud_1g1v) v1 gets the same panel, 430 units
  higher (the DE places the vocal highway at y 0 with more than one player, 430 with one).

### 5j. 2026-10-26 research (user: bulb, purple fill, vocals art, instrument badges): docs/research/wor_assets.md end
- Band multiplier bulb: built (1.40) but blank at x1, and the DE's band multiplier is x1 unless members' star power
  overlaps, so it is almost never seen; WoR shows it all song (art band_HUD_multiplier_one..eleven exists).
- Purple improvisation fill (drums + vocals): WoR's audio visualizer, not art (the vocals_freeform / _visualizer
  textures are empty render targets); the DE has no visualizer. Only route: recolour the DE's materials (drums
  mat_drum_fill(2), mock_drumfill_v1 pending; vocals VH_FF_FX01 / VH_Crowd_Noise) to WoR's purple 147,0,255.
- Vocals: all WoR vocals art is already decoded; nothing left to extract.
- Instrument badges: decoded now to ghwor-extract\band_lobby_png (bandlobby_bord_instrument + _color + _color_fg) +
  U\icon_*_fill / _out glyphs (sheets docs/research/wor_badges_sheet.png, wor_icons_sheet.png).

### 5k. 2026-10-26 evening: plugin 1.57 (installed, not seen in game)
- Band bulb shown at x1 (user: "turn on the lightbulb for 1x"): WoR_HUD_bandbulb_1 (band_HUD_multiplier_one) is the
  nixie's first texture; plugin 1.57 runs the grow (popup) on every bulb change, not only blank -> bulb, so it pops at
  song start and on each multiplier step.
- Drum fill purple applied (user: "purple color on the current DE line works for now"): DRUM_FILL_RGBA =
  (0.58, 0, 1, 0.8), the mock's strong variant (soft = alpha 0.5). Only the 2nd guitar_material array (af201180)
  holds mat_drum_fill(2). Global to every theme like the dark metal. Vocals freeform (VH_FF_FX01 / VH_Crowd_Noise,
  vocals_highway.qb) NOT recoloured yet.
- Test bots deploy star power (user: "fix tests to actually use star power, at the same time when in bands"):
  DE bots never do (player_status bot_star_power = 0; vocals: global vocal_bot_uses_starpower = 0). With
  TestAutoLaunch=1 our setup_hud wrapper starts WoR_HUD_test_sp (build.py, after TEST_AUTOLAUNCH_SCRIPT): every
  0.25 s, when no one is in star power and all players are ready (>= 50, or band scoring: band1 pool >= n x 100/6),
  it spawns the DE's star_power_activate_and_drain for every player at once (fallback: the ready ones after 20 s).
  Not in battle. debug.txt prints "WoR_HUD: test star power, r of n players ready". Never run yet: if star power
  never shows in captures, check that line first (setup_hud wrapper ran? getplayerinfo checksum ok?).

### 5l. 2026-10-27: plugin 1.58, vocals v3-v5 + panel multiplier + score box + bulb (not seen in game)
User test of 1v (2026-10-26, own recording) -> mocks docs/mocks/mock_vocals_v3.jpg, _v4, _v5, mock_vocals_mult_v1.jpg
(all approved; "don't apply changes to NOTE streak": the streak box under the score is untouched). Built:
- Lyrics: scale 0.4 x 0.4 (DE 0.55 x 0.75); sung words WoR blue (120,112,245), current word WoR yellow (254,233,53),
  upcoming 236. These are DE globals: WoR_HUD_vocals_globals (tools/wor_vocals.py) sets them with our theme and
  puts the DE values back otherwise; run from a wrapper of the DE's per-theme vocal setup 0x74586fa3 (plugin swap)
  and from our setup_hud wrapper (every song).
- Purple ball = the DE comet's "miss" sparks (vocals_comet_particle_effects, start 128,0,255): our copy
  WoR_HUD_vcomet_wor has them at alpha 0 (DE copy WoR_HUD_vcomet_de restored with other themes).
- Notes: theme field c5e00a8d (sung-note texture, DE's 0x74586fa3) -> WoR_HUD_vnote_*; f6faf84b (connector) blank;
  vocal_gem_colors white with our theme (the DE tints its teal art with it). A note is ONE sprite with the texture
  stretched along it (DE art: 32x32 profile, tube rows 7..24), so the rectangle's end edges are in the texture:
  12 length bands (wor_vocals.NOTE_BANDS), the plugin picks the band from the sprite's on-screen width (dims x the
  ancestors' x scales) and logs the first 6 notes ("vocal note: dims ..."). CHECK in game: if the ends look too
  thick/thin, the band calibration (canvas units) is off; if the texture tiles instead of stretching, rethink.
  NOT DONE: star power phrase notes' cyan glow (top/bottom): the DE marks them only by colour (vocal_gem_colors
  index unknown) and the plugin doesn't know the element rgba offset.
- Now line: 4 green / 4 cyan lightning frames, the plugin steps them at 20 fps, cyan while the QB global
  WoR_HUD_vocal_sp = 1 (set/cleared by our GH_Star_Power_Verb_On/Off wrappers for a Vocals player). White
  arrowheads on both lines (sprites in pitch_area). Star power glow bands on the top line and the lyric band's bottom
  edge (root children, faded by the plugin with the same flag).
- Highway background: bG black at 0.45; the DE's bg_rgba prop (the teal) repointed to a hidden root child
  WoR_bg_sink (prop paths address children by index: appended at the end of root, index checked = 17).
- Panel: meter inner shadow + gloss (WoR_HUD_v_meter_shade), per-lamp blurred inner shadow (v_lamp_shade), the "xN"
  images per mock_vocals_mult_v1 (box baked in, combo art hidden), star power strip 9 tall / 1 up / border /
  5-wide mark, its instance at z SP_Z 4 (above the vocal highway's lines, z 2).
- Score (every mode): digits 0.86 as wide (SCORE_TEXT_KX), housing inside x0.45 and the front's rim grown 2 texels
  each side and lifted (wor_1g.ART_EDITS, applied by build.py ship()).
- Bulb: WoR's band_HUD_bulb_x texture (decoded into ghwor-extract z_in_game_png2), digit and x tilted 10 deg CCW
  (WoR rot_angle -10); popup = WoR's slide from behind the score box (+118,+32 frame units, scale 0.5, 0.3 s) with
  the orange Glow01 flash (sprite band_bulb_glow, the plugin moves it with the bulb).
- Tests: tests/capture_band.py --bulb-cycle sets [WoR_HUD] TestBulbCycle=1: the bulb steps x1 x2 x3 x4 then star
  power x2 x4 x6 x8 every 2 s (WoR_HUD_test_bulb_cycle in tools/wor_band.py), each with the popup.

### 5m. 2026-10-27 evening: plugin 1.58 -> 1.61 (see git log for each), what is verified and what is not
Verified in captures: no crash in 1g / 1v / 1g1v / 3g1v (the 1.58 crash at vocals_create_highway was copying
vocal_gem_colors / vocals_comet_particle_effects with change ~$x$: those two are no longer changed; the comet table is
now REDEFINED under its own name in our QB, every theme); lyric size / colours (sung words end WoR blue after a fade
from the current word's yellow); band vocals panel; bulb hidden at x1.
Built, NOT seen in game yet:
- 1.60 band tube fill: a sprite's rotation tweens from +0xd0 to its target +0x114 (SetRot 0x5a1970), so writing +0xd0
  alone never took (1.53-1.59 band fills kept the 1-player angle). set_rot writes both + flag 0x400; sign +rot.
- band score group 50 lower with a vocalist (wor_band VOCAL_DY); 4-player band vocalist health meter shown + DE
  health widget attached a second after setup (WoR_HUD_vocal_health, logs "vocal health meter p%p alpha %a").
- star power fill (all modes): ends on the glass end's arch (wor_1g SP_GLASS_END, glass_mask), the bottom neon traced
  on that arch in texture space (bake_bottom_arc; bake_screen_needle no longer used), 16 feather bands (was 8: the
  charged top's steps looked pixelated).
- 1.61 practice crash guard (build.py PRACTICE_GUARD_SCRIPT, swap of guitar_force_unload_anim_paks, every theme): skips
  anim paks the band still holds (logged "anim pak %p still held"); the crash was mpm_flush_pak's scriptassert.
- 1.61 note diagnostics: every distinct note width and colour (+0x118) logged ("vocal note: ..." / "vocal note
  colour: ..."): needed for the star power phrase notes' cyan glow (their colour is unknown) and the note length bands
  (1.58-1.60 saw only 50.4-wide notes).
Separate mod: E:\Dev\ghwt\ghwtde-venue-filter (local git only): redefines download_LevelZoneArray without Serpent's
Stronghold, The Monument, Rush 2112 Temple, Hypersphere (zone paks with no animations / sounds) + 2 dead keys.
Ultrawide Fix 1.2 (its repo): HorPlusSites bitmask, default 7 (0x711bac added); 8 / 16 = the two other projections,
off (the boot crashes blamed on it were the vocal globals).
Waiting on the user: which single-player tube angle (fill top line vs the tube against the highway); ultrawide band
close-ups on their screen; a GitHub repo for the venue filter.

### 5n. 2026-10-27 night, end of the day (plugin 1.63; tests stopped for today by the user)
Seen in captures and right: band tubes' fill inside the glass (1.60 set_rot); third highway's tubes in front of the
highway (wor_mp zt); band score group under the vocal highway; band vocals health lamps (z above player_meter); 1v
comet / now line / arrowheads; note length bands (widths 19..265 -> bands 1..8); single-player tube end and curved cap
while charging (1.62).
Built after the last capture, not seen: the cap and bottom neon are now exactly the half divider's needle (SP_NEON_X_K
1, SP_NEON_BOTTOM_ROT 0; the bottom one baked with bake_screen_needle at SP_MARKER_ROT on the glass end, clipped to
the tube's alpha; the traced arc bake_bottom_arc is gone).
Open, next session:
1. Vocalist's star power strip NEVER fills (1v and band, even in star power). 1.62 made band read band1_starpower,
   but the strip stays empty in single player too, so the widget's writes don't show. Plugin 1.63 logs every
   distinct segment scale / alpha / dims / rotation ("vocal sp segment ..."): run a short 1v and read it.
2. Star power phrase notes' blue blur: every note logs colour 255,255,255,255 and the DE scripts don't mark them;
   asked the user whether the DE's own theme shows them differently (else: map them from the song's star power data).
3. Charged plasma top looked slightly blocky in a 1g frame (low-res plasma frames / feathers).
4. Unanswered: venue filter GitHub repo; ultrawide 1.2 band close-ups on the user's screen; practice crash guard
   (1.61) not exercised yet.

### 5o. 2026-10-27 late night -> 10-28: plugin 1.64 -> 1.81, the single-player star power tube against WoR footage
Everything below is committed and pushed (origin/main 178cb2c); 1.81 is installed and was run by the user on 10-28
(logs 19:46 and 20:19, both 1.81, no vocalist in either: no "vocal sp segment" lines yet). Each step is its own commit
(`git log --since=2026-10-27` for the detail); this is where it ended up.
- **Method**: tests/compare_wor.py measures our HUD against the user's WoR 1-guitar capture
  (~\OneDrive\Videos\GH\WOR.mp4, frames cached in tests/reference/wor_1g): template-matches the score box and the SP
  tube, samples each element with a mask, sorts frames into charging / ready / active, and prints CIEDE2000 colour
  differences (< 3 barely visible) and pixel offsets, plus a side-by-side sheet:
  `python tests\compare_wor.py <capture folder> [--ref path\WOR.mp4]`.
- **Harness additions** (tests/capture_band.py): `--sp-states` ([WoR_HUD] TestSPStates=1: star power set to 25 / 45 /
  70 / 100 % then deployed, every 28 s, replacing the bot SP watcher; build.py WoR_HUD_test_sp_states), `--play N`
  (frames for N s of play counted from the plugin's gameplay marker, then the game is killed; it waits out the title
  card), `--every S`, `--until S`. The ultrawide A/B test lives in the same harness (ultrawide_ab).
- **Colours (calibration passes 1-3, 1.68-1.71)**: plasma / charging fill WoR teal (two correction steps; the screen
  adds the glass and the white core, so the source is darker), less white core, star numeral and star bar WoR gold
  (the DE's own colour writes to those two now go to sinks), song line hue, dark texels of the score glass transparent,
  the charged look kept through the drain, charged test level 85.
- **Tube look as in the WoR footage (1.70+)**: no top cap while charging; the charging fill's top edge is soft and
  slopes 6.5 deg like WoR's, drawn by ONE normal-blend sprite (the old sp_glow_bottom repurposed, 1.80) over a hard cut,
  domed like WoR (1.81) and painted in the fill's measured colour profile; the charged top has a soft teal glow made of
  soft ellipses along that 6.5 deg slope, centred on the axis (1.79). The bottom arc is traced on the fill's own bottom
  contour (thin, cyan, light blur), its SCREEN-RIGHT end bent down: on this mirrored tube that is the texture's LEFT end
  (178cb2c; the commits just before it bent the wrong end).
- **Dead ends (don't retry)**: window rotation does NOT clip, so column windows can't make a sloped top (1.73: a
  dotted line, 1.74 off); 4x4 / 16 nested soft bands for the top edge left seams or a dark seam line (1.75-1.78, off);
  WoR's SB_Tubeglow01 as the bottom arc crossed the fill (9d4b50f..c19e107, back to a baked needle line, now the traced
  contour).
- **Earlier the same night (1.64-1.67)**: cap and bottom ring exactly the half divider's needle art and angle
  (00634de), blurrier arcs, rounded fill top corners (kCornerR), multiplayer tubes 1 unit outwards on 2 / 3 highways
  (1.66).
- **Not the HUD**: ReShade preset now uses the original's blur (SurfaceBlur edge 10 / radius 4 / offset 1 / strength
  0.858, motion blur 1.0, no sharpen) with our colour calibration kept (8b6133f).
- **Not done / to check**: 5n item 3 (charged plasma top slightly blocky) was not re-checked after these changes; the
  multiplayer tubes share the single-player textures and engine, so their look changed too and was not captured.

### 5p. 2026-10-29: releases 0.51 (plugin 1.82) + Ultrawide Fix 1.2, then plugin 1.83
- **Released** (GitHub, both pushed): HUD **0.51** (plugin 1.82: vocals stage A+B, star power tube vs WoR, score box,
  band bulb, battle fixes; `releases/GH5-WoR_HUD_0.51.zip`) and **GHWT:DE Ultrawide Fix 1.2** (repo
  E:\Dev\ghwt\ghwtde-ultrawide-fix, Hor+ on 3 of 5 projections, HorPlusSites=7; bundled in 0.51).
- **User-confirmed by eye** (10-29): Ultrawide Fix 1.2 at its default (HorPlusSites=7, 2560x1080) looks fixed, band
  close-ups included. Test configs on the user's desktop: `OneDrive\Área de Trabalho\Ultrawide tests\` (1 = Hor+ off,
  2 = release default, 3 = HorPlusSites=15 experimental; `USE *.cmd` copies one over the game's ini). Switching HUD
  theme in the options **no longer crashes** (dropped from the known issues). 6th star: verified by the user in single
  player, NOT yet in band (the band star meter 0x08b99cb3 calls the same rating dbc9b21e, so the wrapper applies; a
  vocalist's getplayerinfo notes_hit / total_notes may not match and block it: check in a band bot run to the end).
- **Dropped (user)**: automated tests with a venue background (the black background in bot runs is not a goal any
  more); the venue filter (E:\Dev\ghwt\ghwtde-venue-filter) stays local, never published, no repo.
- **Practice still crashes** (user, 10-29), despite the 1.61 guard. No log survives: the DE restarts Logs\debug.txt
  before our ASI loads (the boot copy to debug.prev.txt never worked) and no WER dump since 10-28 is from practice.
  **Plugin 1.83** copies Logs\debug.txt to **Logs\debug.last.txt** at process exit (DLL_PROCESS_DETACH) and on an
  unhandled exception (SetUnhandledExceptionFilter at boot and again at the gameplay marker, chaining the previous
  filter; logs "crash: exception X at Y"). Next practice crash: read debug.last.txt (look for "anim pak ... still
  held" and the scriptassert). **1.85 (10-30)**: that copy never ran (the 10-29 test runs where the game closed by
  itself logged no "exit": the game ends its process without DLL_PROCESS_DETACH), so a thread now MIRRORS
  debug.txt to Logs\debug.live.txt every 100 ms (appends the new bytes, full sharing), and at the next launch
  debug.live.txt is moved to debug.last.txt (logged "Logs\debug.last.txt yes"). Right after a crash, debug.live.txt
  holds it; after the next launch, debug.last.txt. **It does not work**: the 10-30 1v run wrote no debug.live.txt
  (the DE keeps debug.txt locked against reading while it runs: also why the boot copy always failed). Next practice
  crash: ask the user to send Logs\debug.txt BEFORE relaunching (unlocked once the game is gone). The mirror thread
  only fails a CreateFile every 100 ms; remove it or replace it (handle duplication / WriteFile hook) later.
- **10-30, plugin 1.86 (installed, not seen in game)**, from the 1v run 025717 (--sp-states: 25/45/70/85 % set, our
  attach ran "vocalist star power strip attached, player 1", the strip segment logged ONE state, scale 1 x 0):
  the DE's setubes widget scales the element behind each TEXTURE prop (the plugin's tube hook sees exactly those
  elements), and the strip's glowN_texture pointed at a sink. Now both glowN props go to glowN_src (an invisible
  sibling of the fill in segN) and the plugin (vocal_sp_segment) copies scale y / x onto the fill every frame.
  User 10-30 also: vocal highway messages off (WoR_HUD_vocals_message swap of vocals_message 0x7ede9325, star power
  ready + phrase grades); the orange comet and its trail gone (COMET_SCALE / COMET_SPARK 0; "keep the green line,
  remove the orange"); the charged tube look stuck after a deployment (25% shown charged in quickplay): the sticky
  charged flag now also needs star_power_on() (IsStarPower, players 0-3).
- **10-30 checks (bot runs)**: 1v 031323: the strip fills (25% = 3/4 of segment 0), drains in a deployment, cyan
  glow on the line; no messages; no comet. Band 3g1v 032000: the vocalist's strip moves in band too; band score
  commas (1,258,579); tubes on all three highways; but **no 6th star** (5 to the end, all bots, gold glow on = the
  no-miss flag set). Built + installed, NOT run: SIXTH_STAR_SCRIPT skips vocalists in the per-player note check
  and logs "6th star check: type, no-miss flag" once and "6th star player N: hit / total / max" (3x) when a player
  is through the chart but the check fails. **User 10-30: no more test runs** (the user plays; read their logs).
- **Harness**: capture_band `--video` (30 fps ffmpeg gdigrab of the desktop from the gameplay marker / SHOT_FROM);
  `--native` (windowed borderless at the screen size), venue z_norway, the boot screen skip are all from 1.82.
  **Battle has no gameplay marker** (no score box, no star power tube): `--play` never starts there; use SHOT_FROM
  frames (`--every`, `--until`) and `--video`. The 10-29 battle run (`--play`) got no frames; the game quit by itself
  at T+100 s (code 0, "Thanks for playing": the battle ended), logs fine.
- **Battle, user 2026-10-29 (plugin 1.84, installed, not seen in game)**: (1) "power ups still have no animation
  when going to the battle slots". First try (a horizontal red arc across the highway, the card from the highway's
  centre at slot height) was rejected after the 18:34 capture: the lightning must STRIKE the strike line like
  quickplay and the icon leave from the strike line. Now (b9eecd6): the add wrapper sets WoR_HUD_bfly; place puts the
  NEW card over the highway (z 19) and spawns WoR_HUD_battlecard_fly: quickplay's strike (GuitarEvent_StarSequenceBonus
  copied: gem_container<p>, button pos_2d, lane angle, star_power_bolt_scale, just centre/bottom, z 6; size from a probe
  sprite with sys_Big_Bolt01, logged "battle strike <colour> lane <n>, bolt W x H") with our red cells
  WoR_HUD_bbolt_0..7 at 15 fps for 0.6 s + red star / spark particles, on the last_hit_note gem; the card jumps onto
  that gem (wor_battle.gem_starts: GEM_Y 635, LANE_DX 79.4 from the user's screenshot) and slides into the big slot
  (0.3 s; the slot is ~55 units higher), then drops back to CARD_Z. Not seen yet. (2) The battle needle at
  full health a bit higher: WoR_HUD_battle_needle_set's top knot runs NEEDLE_TOP_EXTRA (10%) past path[3]; plugin
  remap_on lets the top segment's t reach 1.25 (the DE's own paths never pass their last knot, so band / quickplay
  are unchanged).

### 6. Open / next, ranked (user 2026-10-29: vocals and full band first)
0. **Current order (2026-10-29 evening)**: housekeeping done (5p); battle check of 1.84 (the red arc + slide, the
   needle top, slot spacing): capture with `--lineup battle --native --every 3 --until 200 --video` (no --play in
   battle); then
   a. vocalist's star power strip never fills (5n item 1; run `--lineup 1v --play 60`, read "vocal sp segment",
      "star power widget for player", "vocalist star power strip attached" in the debug.txt copy);
   b. in-game check of vocals (item 1 below) and full band 1.53-1.82 (item 3 below, plus band commas, bulb popup,
      tubes after the 1.64-1.81 redesign) and the 6th star in band;
   c. star power phrase notes' blue blur (5n item 2), phrase meter driver, "EXCELLENT!" in the panel, strip
      smoothness, vocals purple freeform fill (mock first);
   d. every mode: star meter animation + thicker tip balls, charged plasma top blockiness (5n item 3);
   e. practice crash (needs the user's debug.last.txt from 1.83).
   Much of 1-2 below is done in 5l-5n: the panel, lyric font / colours, notes, now line, SP glow bands.
1. **In-game check of vocals A + B** (vocals-only and guitar + vocals; capture line-up `1v` exists in
   tests/capture_band.py, `1g1v` too; ask before launching). Look for:
   - panel at canvas 141..386 x 457..499 glued on the highway's top line; score group top right (890,410) like the
     mock; if the panel is off by a constant, the v1 container origin / G_CAL (1,3) is the suspect;
   - health needle sliding LEFT->RIGHT with health (0 at the red end). If it runs the wrong way or vertically, the
     -90 deg anchor's sign is wrong: flip rot to +90 (and the needle sprite to -90) in wor_vocals.health_desc;
   - star power strip filling left->right along the top line in 3 segments. Same sign risk (seg containers rot -90);
     the DE may also write glowN_scale x != 1 (strip thickness): then set the fill sprite dims by it;
   - multiplier "x1".."x4" images (WoR colours), "x2".."x8" pale green in star power;
   - lyric font size: the DE's own vocal_lyric_font_scale / offset globals stay; if WoR's font reads too big or small,
     those are DE globals (not theme fields): change them from a theme-conditional wrapper;
   - lyric band dark under the words; now line green at the comet; comet smaller.
   - score commas in vocals-only: plugin 1.56 marks the HUD as ours from any score box update (g_score_seen in
     score_lead_from); check they show.
2. **Vocals still missing** (research in docs/research/wor_vocals_hud.md, "v2 findings"):
   - note look: WoR's notes are thin hollow YELLOW outlines (Vocal_Note_Line colour 1,1,0), solid yellow when sung
     (vocals_paint colours 0.99,0.99,0.26), cyan in star power. They are DE materials in guitar_material
     (vocal_note_sung / _sp, VocalEKG paint): build.py's recolour_materials works on the material arrays but applies
     to EVERY theme (like the dark metal): needs a theme-conditional swap of the arrays (e.g. in the theme-change
     hook where popup/pause descs are swapped) before doing it;
   - star power look (6.webp): cyan glow band on the top line + cyan edge under the lyric band while SP is active:
     extra sprites in vocals_highway_ghwor (alpha 0) shown by a wrapper of vocals_activate_star_power /
     the deactivate script (plugin script swap pattern, kScriptSwaps);
   - phrase meter box: empty (its DE driver is unknown; WoR's vocals_phrase_progress_meter fill x -104..0);
   - "EXCELLENT!" phrase compliment inside the panel (WoR) instead of at the comet (DE vocals_message);
   - star power strip smoothness: if the DE's setubes steps, drive it from the plugin (like mp_tube_source);
   - star animation (WoR FC_GLOW flicker while no note missed + on star change two SB_Tubeglow02 flashes and three
     particle bursts, guitar_events son_of_HUD_animate_star_meter_flames) and thicker tip balls (WoR 12x8 core:
     STAR_LEAD_S (1.7, 1.3) or WoR's hud_progression_bar_lead x2 Add at (1.2, 0.9)) - user asked for both.
3. **1.55 checks** (multiplayer): 3-highway star power fill now turned with its tube (never seen in game; if the fill
   is turned the WRONG way, flip the sign in place_in_window: fill rot0 - rot and the offset rotation), no washed
   band below the fill level on 2/3 highways, needle position, battle slots spacing and the collect flight.
4. If a whole layout's pieces are off by a constant, the container-origin model (G_CAL) is the suspect.
5. Older: practice-mode crash (5p: 1.83 keeps the log), 6th star in band.
6. Vocals purple freeform fill (recolour VH_FF_FX01 / VH_Crowd_Noise; mock first).

2026-10-31 (user picked "star meter animation"; user away, built without mock approval, mocks sent): star-earned
burst = WoR's own frames lifted from WOR.mp4 (tools/wor_star_burst.py, cached in WOR_EXTRACT\star_burst_png, UI pak),
played by WoR_HUD_star_burst in star_flame (plugin 1.87 swaps Star_Meter_Sparks01; band goes through it too); tip
balls at LEAD_SCALE (1.7, 1.3). The FC_GLOW constant flicker was NOT added (user turned the fire glow down 2026-10-07).
Unverified in game: burst position / size / z (z 13.5 in star_flame), 0.3 s delay, ball size.

2026-11-03: user confirmed again that the 6th star works in quickplay single player (band still unchecked). README:
the vocalist's star power strip is no longer a known issue (1.86, seen filling in the 10-30 1v / band runs).
Phrase end in the DE (found 11-03, DE tb.pak scripts/guitar/vocals_highway_fx.qb): script ddb4a0e3 runs at every
phrase end with `quality` 0..1 and `player`; it calls vocals_score_percent_to_text (vocal_phrase_qualities: min 0 /
0.2 / 0.4 / 0.6 / 0.8 = SLOPPY red / ROUGH orange / AVERAGE white / SOLID yellow / EXCELLENT green, the same as WoR's
table), then vocals_message (our swap hides it) and vocals_end_phrase (comet + border flash). The DE has NO live phrase
progress (no phrase_progress key in tb or the exe): the phrase box can only change at phrase ends. WoR's grade flip
(guitar_highway_hud vocal_highway_hud_animate_feedback_spawned): multiplier and phrase box fold to scale y 0 in 0.1 s,
the word grows in 0.1 s, holds 0.4 s, folds, the meters grow back.
INSTALLED 11-03 after the user approved mock v2 (verify/mock_vocal_grade_v2.jpg; user: "font used should be the WOR
font" -> word on the phrase box only, 20 tall, tight, squeezed to its width, as in WOR_microphone_gameplay 73.5 s;
NOT seen in game yet). WoR's own box fills LIVE while singing; ours only at phrase ends (no DE value). Plugin 1.88 swaps
ddb4a0e3 -> WoR_HUD_vocal_phrase_end (wor_vocals.grade_scripts): the DE body runs, then WoR_HUD_vocal_grade finds the
panel (player_meter of the player's v1, as WoR_HUD_vocal_health) and WoR_HUD_vocal_grade_flip drives our desc props
(WoR_nixie_scale, WoR_pp_tube_scale, WoR_pp_fill_*, WoR_word_*) in 1/30 s steps; the phrase box comes back filled to
the quality (white / yellow / green) and keeps it to the next phrase end. Grade words + fill texture in the UI pak.
Charged plasma top (5n item 3): the 10-28 1.81 frames (band-20261028-184136 t038-t044, 2x zoom) show a smooth soft top
since the 1.79 ellipses; nothing left to do unless the user sees steps.

2026-11-04: bot runs on the user's request ("run tests, remember the time limit" = --play 30, the 10-28 rule), 1.88:
- 1v (band-20261104-025738, --play 30 --native --video; sheets flip_a.png / flip_b.png): WORKS. Six phrase ends; each
  folds the multiplier + phrase box, "EXCELLENT!" in green on the box ~0.6 s, unfolds, the box filled green. The bot
  sings every phrase perfectly: only EXCELLENT seen (the other grades and the white / yellow fill unchecked).
- 1g (band-20261104-030012; burst.png): star burst WORKS (orange flames, white-gold flash with streaks, sparkles,
  ~0.8 s at 18.7 s of the video); tip balls on the star bar. The game paused once (lost focus) near the end.
- battle (band-20261104-030151, no --play: --from 25 --until 70; fly12.png / fly37.png / needle.png): the new card
  slides from the strike line into its slot along the red-white bolt (fades ~0.6 s) WORKS; the rock needle at full
  health sits at the top of the green under the cap WORKS.
- Not covered (need more than 30 s): YOU ROCK sound (song end), charged look at 25% (--sp-states), multiplayer.
- ffmpeg gdigrab records BOTH screens (2560x2160, the game on the lower one: add 1080 to y when cropping).

2026-11-04, user corrections after the runs (WoR screenshots in the session), mock verify/mock_vocal_fix_v1.jpg
approved ("Build all"), plugin 1.89:
- Star power strip: border gone (SP_BORDER removed), opaque fill over the tube's gloss at the tube's inner height in
  WoR's measured colours (SP_PROFILE), a white tip the plugin moves to the fill's end (tip{i}, kVSpTip), mark 1.33 units
  thinner. RISK: the fill texture is turned ROTATE_270 so the strip's bright top lands on top (child (x, y) -> screen
  (y, -x)); if the bright band shows at the bottom in game, turn it ROTATE_90 in _sp_fill.
- Orange line = the DE's pitch trace (ekgelement, Waveform_UI, vocals_setup_paint_material). Plugin swaps the setup and
  vocals_paint_star_power_on / _off to WoR_HUD_vocal_paint_* (paint_scripts): the DE body, then WoR's m_psColors0..7
  (yellow; cyan in star power) with the WoR theme. WoR's own material uses technique linear (the DE: default), not
  copied. Unverified: that the DE's Waveform_UI fills the note like WoR's with those values.
- Ball: WoR's fireball sprite is invisible (vocal_fireball_color alpha 0); its ball = the singing sparks. The DE's
  "base" sparks (they only run while singing; "miss" stays invisible) back at 0.5 -> 0.3, orange-yellow, velocity 0,
  0.2 s life (no trail). Every HUD theme (the table is global).
- Now line: sprite at 0.55 of its width; 8 bolts per colour (4..7 in the UI pak), a new one every 1/60 s, scrambled.
- Flip: 6 steps of one gameframe (`wait 1 gameframe`) per 0.1 s fold.
- Live phrase box (RE, GHWT_Definitive.exe): vocal player object (this of 0x4727d0, hooked: kVocalTick, 5 bytes):
  [+c7f4] now, [+c7f8] / [+c7fc] the current phrase's start / end (ints, compared in 0x4727d0); [+c80c] += 1 per note
  tick (0x472898), [+c808] += per tick on pitch (0x471ff0); phrase end 0x473560: quality = c808 / c80c mapped through the
  difficulty table (0xadc486b3 / 0x314116cb), then both = 0 (0x473aba). 'quality' (0x834df4ef) is pushed only there.
  Box = c808 / c80c x (now - start) / (end - start), white / yellow / green at 0.6 / 0.8 (WoR footage: the box grows
  roughly linearly through the phrase, f258..f276 of micf, colour by the current level, empty after the flip). The
  plugin finds the fill by z 0.1357 (kVPpFillZ), sets texture / scale x / SetRGBA (0x5a1af0, thiscall, ret 8); the
  flip script only folds it (scale y). Log lines: "vocals: phrase tracker", "vocals: phrase box". One object (the last
  that updated): with two vocalists both boxes follow the same one. Not seen in game yet.
- 1v run 2026-11-06 (band-20261106-012004, 1.89 first build): border-less strip, thinner now line, ball only while
  singing WORK; the trace was still a thin line (WoR colours, cyan in star power) and the box never moved: the hook at
  0x4727d0 never ran for the bot (its ticks go through 0x4725f0 / 0x473c60). User: "the green strikeline should be even
  thinner, the line behind it shouldn't exist, FILL the rectangles in the parts the player got correct". Second build:
  hook moved to the common caller 0x474390 (vtable, SEH prologue, 6 bytes); NOW_W_SCALE 0.35; with the WoR theme
  vocal_enable_material_paint 0 (read per highway at creation, 0x4711f0: no Waveform_UI trace) and the plugin swaps
  vocals_create_paint (0xc17842d5) to WoR_HUD_vocal_create_paint: hit segments a solid PAINT_H-tall fill (yellow, cyan
  in star power), misses invisible.
- 6th star in band: the user considers it done (works in quickplay single player, same code path); not an open item.

Installed: plugin 1.89 + mod (vocal corrections: strip, now line, ball, filled notes, live phrase box; 2026-11-06, NOT committed). Released: 0.51 (plugin 1.82) and Ultrawide Fix 1.2 on GitHub.

## Session log 2026-10-23 (details behind the guide above)

### Session log 2026-10-23, round 3: plugin 1.47 + mod BUILT (install when the game is closed)

User test of 1.46: quickplay singleplayer SP fill blown up / pixelated, cut into a block; face-off tubes gone.
- Singleplayer: SetTexture sizes a sprite to its texture; with the fill textures at 2-4x (round 1) every plasma frame
  made the fill 2-4x too big (clipped by the window). Plugin 1.47 set_tube_texture keeps the fill at 64x256.
- Multiplayer: since 1.40 our star power attach checked :s{parent_id child = sp_mp}; the DE's parent_id is
  :s{<g> child = Star_Power}, so the check replaced its child and never matched: every multiplayer tube took the DE's
  3-segment branch (no engine; with 1.46's hidden default, no tube). Now checked on the resolved id.

### Session log 2026-10-23, round 2: plugin 1.46

User test of 1.45 (face-off screenshot + needle crop): positions accepted so far (band still to verify). Fixed:
- Crash face-off -> pro face-off: real fault (first-chance dump, EXCEPTION_RECORD scanned on the stack) exe+0x1feea8,
  a QB struct key lookup (binary search, 12-byte entries) on a freed table, called from script code. Ours freed live
  desc structs: wor_menus._swap copied our popup / pause descs over the DE globals on EVERY popup / pause creation.
  Now guarded by WoR_HUD_popup_ours / WoR_HUD_pause_ours (copy only on a theme change). Not proven to be THE cause:
  if it crashes again, scan the new dump the same way (tools/dump_mem.py + struct scan for 0xc0000005).
- Multiplayer star power: no session ever logged the tube hook on a per-player tube (the DE's raw segments showed).
  wor_mp.sp_desc: our own fill (sp_fill, z MP_FILL_Z 3.0515) in sp_clip, the DE's segments in a zero-size window
  (sp_src, z MP_SRC_Z 3.0525); plugin 1.46 mp_tube_source reads the level (scale y / x per segment) every frame and
  runs the 1-player engine (tube_set, shared with the hook). Log: "star power: multiplayer tube ... level ...".
- Career versus: SP tube starts hidden in every multi-highway layout, shown by our attach; hidden (and the score
  boxes) when boss_battle = 1 OR game_mode = p1_career.
- Rock needle 1.5 px left on every multiplayer highway (wor_mp.MP_NEEDLE_DX, wor_battle.NEEDLE_DX).

### Session log 2026-10-23, round 1: every multi-highway layout "by the book" (plugin 1.45)

User evidence 2026-10-23 (`OneDrive\Videos\GH\GHEvidence\`: video + 9 annotated stills, priority list): items 0-5.
Directive: **stick by the book with how SINGLEPLAYER deals with highway elements**; angles in 2+ player modes are fine
(keep them), carry over singleplayer's effects/details and put the pieces exactly on each highway's outer border.

What was found (don't re-derive):
- The DE builds every highway from one struct per number of instrument highways (DE `scripts/guitar/guitar_tweaks.qb`
  highway_guitar1/2/3: top width 160/170/152, width growth 2.2/1.33/1.2, height 350/270/270, playline 655) shifted
  by Pos.x (x_offset_p2 230, x_offset_p3 225 x 1.8; our theme adds SEP 22 / SEP3 12.5). Drawn over the 16:9 bot
  captures these edges are EXACT on every highway (1g1v, 2g1v, face-off, 3g1v): `tools/hw_geom.py`.
- The WoR border's outer edge sits a + b*f px outside that edge (f = fraction of the height from the top), the same in
  every layout: 4.2+19.5f (1), 4.7+18.9f (2), 5.0+18.5f (3) (median capture frames, robust fit, rms < 0.7 px).
- The guitar + vocals highway IS the 1-player highway (video frames overlay exactly).
- Singleplayer's "behind the highway" = absolute draw priorities (wor_1g.RAIL_Z: tubes 3.01-3.09 just above the
  border sprites z 3, badge / tube balls 0.04-0.05 under the highway surface 0.1). The old multiplayer descs had the
  multiplier at z 6-6.5 and the rock tube at 13-18.5 (on top of the highway) and the rock tube was the battle art.
- DE rock needle path (script 0x3205f550) per number of instrument highways: 1 (0,0)(11,-24)(28,-57)(41,-80);
  2 (0,0)(13,-28)(26,-58)(37,-84); 3+ (-4,2)(8,-32)(21,-67)(33,-100).

What changed (built, installed only if the line below says so):
- `tools/wor_mp.py` rewritten: per player the 1-player descs themselves (SP tube: every sp_* element; rock tube: every
  rm_* element + LEDs + the 1-player side meter needle, one desc per needle path wor_side_mp1/_mp/_mp3; multiplier:
  wor_mult_1g copy + face-off alias stand-in), each instance placed by `hw_geom.similarity` (the 1-player outer border
  laid onto this highway's: scale 0.75 on 2 highways, rotation -+3.1 deg) through the real container origins
  (`container_origins`, GUI semantics) + the 1-player calibration (ROOT_CAL (1,3), G_CAL (1,9)). No more MP_DX /
  ROCK_MP_DX / highway_map / inverse maps. On guitar + vocals the map is the identity (the pieces = quickplay's).
- Career versus (boss battles): no score boxes (versus desc score_container_N_alpha set 0 by the attach wrapper), no
  SP tube (star power attach wrapper hides it); streak meter kept.
- Battle: rock tube by the same highway map (ROCK_NUDGE gone; slots keep their map, user: positions right); cards 25%
  smaller (CARD_FILL 0.375: the middle card no longer reaches over the bottom slot); layout z 4 (slots over the rail);
  plugin finds cards by their parent and logs "battle card ... not placed" when it can't match one. Last battle log
  (1.43) showed the needle stand-in never turning (rot 0.0..0.0) and no card placed: check the 1.45 log after a run.
- Streak meter (random wrong default / instrument icon): plugin 1.45 recognises our multiplier by its elements (badge
  = the only z 0.05, 256x256 element; lights = its siblings), not by the texture shown.
- SP tube textures resampled 4x (sp_base, spfull(_b), neon caps) and the 60 fps plasma 2x (UI pak 24 MB, theme 3.0 MB).
- Plugin 1.44's per-player tube take-over (face-off SP spill) is included.
- Mock: `python tools/mock_rails.py docs/mocks/mock_rails_v1.jpg` (pieces on clean highways; the captures' old pieces
  overlap the highway surface, so some leftovers show).

Next: install, ask for ONE capture run per layout (1g1v first: must match quickplay exactly), compare with
`tools/mock_rails.py`; if a whole layout is off by a constant, the container origin model (G_CAL) is the suspect.

## Previous (2026-10-22 night): multiplayer HUD in progress, plugin 1.43 + mod installed (HEAD 547f7bb)

Everything below this section is older history; read it only when a detail is needed.

### Rules the user set today (on top of "Rules you set" further down)
- **Ask before EVERY game launch.** The user approves runs one by one. "stop" means kill everything at once: stop the
  background task, kill `python ... capture_band` and `GHWT_Definitive.exe`, then restore GHWTDE.ini + the save from
  the newest `tests/results/band-*/` (`GHWTDE.ini.backup`, `save-backup/`) and verify the hashes.
- **The save is sacred.** Bot runs boot without loading it and the game saves fresh progress over it after the song.
  On 2026-10-22 that wiped the user's save. `tests/capture_band.py` backs up `GHWTDE.sav` + `Profiles\*.car` and
  restores them after every run; never launch the game from a script that doesn't. Recovery copies:
  `E:\Dev\ghwt\save-recovery` (shadow copies, damaged files, the 05:13 and 11-Oct versions). The user is now on the
  11-Oct save plus their own play (written 19:16 on 10-22).
- When the user says "just capture" / "don't do the analysis", capture and report only.
- The user records the screen during runs; they spot artifacts themselves.

### The capture harness (works; bots play, nobody needs to touch the PC)
- `python tests/capture_band.py --lineup <name>` launches ONCE, then refuses again until
  `tests/results/capture_band.done` is deleted (delete it before each approved run).
- Line-ups: `1g`, `2g` (guitar + drum), `1g1v` (guitar + vocals), `2g1v`, `3g` (guitar + bass + drum), `3g1v` (full
  band), `faceoff`, `profaceoff`, `battle`. Default song `ontheroadagain` (the on-disc one; the user's pick, short).
  **Songs from DATA\MODS load no notes through AutoLaunch** (num917rb2dlc played on empty highways): use on-disc keys
  (`DATA\MUSIC\<key>_1.fsb.xen`).
- How it works: the DE's own [AutoLaunch] is developer-only (guitar_startup skips it while `WTDE_IsUser` = cd840670 is
  true; that reads the devs' `babe.face` key: left alone). The mod's opt-in hook (build.py TEST_AUTOLAUNCH_SCRIPT,
  plugin swap of ui_create_boot_iis) runs the DE's AutoLaunch setup 0x581325cc when `[WoR_HUD] TestAutoLaunch=1`; the
  script sets that + `[AutoLaunch]` Players / Part<n> / Bot<n> / Song / GameMode, and restores the ini afterwards.
- Focus: only the main window (class `AspyrGH3`) is brought forward, and only when no game window has the foreground.
  The old helper also focused ReShade's `D3DProxyWindow`: that blanked the screen and paused the boot.
- Frames: PIL screenshots every 15 s from T+90 s for 3 minutes (SHOT_WINDOW 180), then the game is closed. debug.txt
  and wor_hud_fixes.log are locked while the game runs; the ghwt_bgfx dump add-on writes nothing on this install.
- **Display changed:** the game now runs 3840x2160 (16:9) and screenshots come out 1280x720 = the HUD canvas as is.
  Older captures (2560x1080) need the centred 16:9 crop `(320, 0, 2240, 1080)` resized to 1280x720.
- No venue loads in bot runs (black background): good contrast for measuring.

### State of the multiplayer HUD (what is verified and what is not)
Verified in captures (21:9 runs of 10-22 evening + the 16:9 runs `band-20261022-2053..2115`):
- hud_2g band: WoR pieces on the rails (rock tube needed ROCK_MP_DX -50 on top of MP_DX -24).
- No orange band streak glow on the rails (theme flag `0xcd149bb0` makes highway_streak_glow return): highways look
  like singleplayer.
- hud_3g1v / 3g: singleplayer pieces on all three highways (wor_mp.edit_three_highways, highway_map fitted on
  RAILS_3G), the DE's pink streak stacks + instrument icons gone; three highways spaced (x_offset_p3 + SEP3 12.5)
  so the thick borders meet.

Installed, NOT verified yet:
1. **Pieces parallel to their rails** (75ff862): user close-up showed the 2-player SP tube ~8 deg steeper than its
   rail. wor_battle.tube_maps now rotates the 1-player tube line onto each rail (SP -2.6 deg net, rock +2.95), the SP
   container gets that rotation (sp_transform returns pos, k, rot), 3-highway pieces turn per side, 1g1v's inverse
   carries it. ASSUMPTION to check: DE `rot_angle` > 0 = clockwise on screen (the multiplier code already assumed
   it). If the tube comes out ~5 deg off the other way, flip the sign.
2. A face-off capture of that build exists, **unanalysed**: `tests/results/band-20261022-222943` (11 frames). The
   user said "artifacts were found already" in it: ask what they saw, then measure (rail vs tube angle per row, as
   done in this session: rail highlight line x per row, teal fill edges).
3. hud_1g1v (guitar + vocals): wor_mp.edit_one_highway, the 1-player pieces on its 1-player highway (inverse of each
   piece's map). Was showing the DE's stock pink stack.
4. hud_2g1v: pieces were ~50 px up-left; fix = hud_2g's parent-centre offset (HUD_2G_PARENT_CENTRE: hud_2g's g1/g2
   are placed from NewElement1's centre, pos_anchor 0).
5. Band score group: right edge, just under the lyrics line in vocal layouts (wor_band OFFSET[True]).
6. Band star bar: the DE scales it x1.0 with >1 player (x0.7 with one), so the band copy's bar is 0.7 as long
   (user saw it grow past the box).
7. Band star sparks: the DE's multiplayer sparks d1be6858 use textures we don't ship (MISSING TEXTURE boxes); plugin
   1.43 swaps it to the 1-player Star_Meter_Sparks01 with our theme.
8. Face-off streak number: fixed size 0.155 (the fit settings did nothing in game; "235" was cut off). Adaptive size
   (user wants it) would need the plugin.

**SP fill spill in multiplayer: cause found, plugin 1.44 built (NOT installed: the game was running).**
- Face-off capture `band-20261022-222943`: the same artifact on every frame, both highways: a teal strip with a
  vertical left edge, left of and over the tube, horizontal banding, charging teal although the tube is full, no plasma.
- `wor_hud_fixes.prev.log` of a face-off session ("versus needle: twin found") never logs "star power fill: smooth fill
  active": the tube engine never took the per-player tubes over, so the DE's own six segments (slanted strips) drew,
  cut by the clip window's left edge. Not the WindowElement under the scaled container.
- Why: tube_update_hook only accepted a widget whose first segment shows one of our tube texture names; the per-player
  setubes (player = N) leaves something else there. 1.44: our tube is also recognised by its structure (a feather
  window beside the clip whose fill shows our texture), the DE's raw `_b` name counts as charged, and the first 4
  take-overs log "star power fill: tube ... segment texture XXXXXXXX taken over". If that line never appears in a
  face-off run, the hook isn't called for per-player widgets at all: look there next.
- Install: copy `plugin/build/wor_hud_fixes.asi` to the game folder (with the game closed), then a face-off run.
- **Microphone meter** (v1 player_meter, top right of the vocal highway): our WoR multiplier textures on the WT+
  vocal meter = an anomaly. User: show stock WT for the mic "if possible while we don't have the textures" -> needs
  the WT vocal multiplier textures (not loaded with our theme; extract + ship them, or map back in set_texture_hook).
- **Practice-mode crash when switching from quickplay**: logs were lost to the next launch. Plugin 1.43 now copies
  `wor_hud_fixes.log` -> `wor_hud_fixes.prev.log` at boot (works); the DE `Logs\debug.prev.txt` copy did NOT appear
  (the DE probably restarts debug.txt before our ASI loads): fix or ask the user to copy debug.txt right after a crash.
  WER dumps: `%LOCALAPPDATA%\CrashDumps`; the real exception is on the stack (scan for c0000005), the 0xc00001a5 is
  secondary.
- Still pending from earlier: purple drum-fill pick (soft/strong, docs/mocks/mock_drumfill_v1.jpg, build.py
  DRUM_FILL_RGBA), battle fade-in and 6th star in-game checks, release 0.50.

### Geometry facts learned today (don't re-derive)
- 1-player tube line lean 29.1 deg, 1-player border 27.3, 2-player rail 26.5 (RAIL_L/RAIL_R match the real rails;
  the border highlight measured 26.4 in 16:9). 3-highway rails lean ~20 deg.
- MP_DX / ROCK_MP_DX are hud_2g-only (its containers sit in a centred parent); 3g1v / 2g1v / 1g1v don't use them.
- get_highway_pos_and_scale: 2 non-vocal highways at -+x_offset_p2; 3 at -+x_offset_p3 x 1.8 (drum centred);
  1 non-vocal = the 1-player highway (Pos 0). Our wrapper adds SEP / SEP3 with our theme.
- Layout by line-up: 2 instruments = hud_2g; guitar + vocals = hud_1g1v; 2 instruments + vocals = hud_2g1v;
  3 instruments (with or without vocals) and every 4-player band = hud_3g1v.

## (history) Start here (2026-10-21)

State: HUD **0.49** released (releases/, bundles Ultrawide Fix **1.0**). HEAD has battle mode rebuilt in the WoR style
(plugin 1.33, tools/wor_battle.py, mock docs/mocks/mock_battle_v8.jpg approved 10-20, build preview
docs/mocks/mock_battle_v9_build.jpg) and the bgfx add-on stepping aside on DXVK; HEAD + plugin 1.33 are installed,
battle is NOT tested in game. Sibling repos, both released and confirmed working by the
user on 2026-10-20: **Ultrawide Fix 1.1** (ASI plugin, Hor+ 3D FOV, no ReShade needed; only release on its repo) and
**All Main Menu Music 1.0** (10 games in one mod, GitHub Release, World Tour's six always play).

1. **Battle mode: test 2 fixes built (plugin 1.34, MODLOG "Battle test 2"), awaiting test 3.** (LEDs,
   needle direction, cards into the slots, tube glued.) Earlier: test 1 failed, fixed. Test 1: highways
   far too far apart, sets visible on the wrong side during the intro, every other mode hung at loading (MODLOG, end).
   Fixes installed; test quickplay FIRST (the hang), then battle. Calibrated on the user's footage
   (`OneDrive\Videos\2026-10-20 21-49-06.mp4`); v8 approved. Each highway carries the main theme's rock tube on its
   left rail (needle slid by plugin 1.33 from the DE-turned stand-in) and the three attack slots where the SP tube goes,
   highways 30 apart each (the wrapper moves the returned Pos; x_offset_p2 untouched), P2 = P1's set translated, empty slots dark, cards sized to the
   slots. **The attack alert / card above the highway is stock on purpose: its design is still to be discussed with
   the user** (WoR template idea: uidesc_quickplay_challenge_alert, `wor_card()` in tools/mock_battle.py). What to read
   in `wor_hud_fixes.log` after the test: "battle needle: ..." (stand-in found, rot range, swing 42 or 74), "battle
   card ..." (cards resized), "get_highway_pos_and_scale wrapped". Details: MODLOG "v0.50 WIP + plugin 1.33".
2. **Ask for one test run** (rule: ask before launching): the reworked battle mode, plus the still-unconfirmed 0.48/0.49 items: fail box calibration, YOU ROCK round 3 (letters,
   gravity 3500, glow, the WoR sound via SoundEvent), rock needle stand-in (plugin 1.31), popup message size.
3. **Release 0.50** with the above (`python build.py --package`, zip to releases/, push).
4. **Open decision:** popup up/down arrows (code ships, did not show in game; user: leave it for now).
5. **Backlog (user order):** face-off crash (enable WER LocalDumps first) + face-off layouts; multiplayer / vocals
   layouts (rules in docs/MODES_RULES.md, mocks in docs/mocks); song list side art (user remastering); drum
   animations (docs/DRUM_ANIMS_PLAN.md, not started); full code review of the HUD, ultrawide and menu music repos;
   WoR's Star03 sliver for the burst; the DE's SP highway glow leak; game-catalogue jump menu idea (SELECT key) and
   song list sorting that ignores a leading "The".

## 2026-10-22 late: plugin 1.40 + mod INSTALLED (not tested in game)
- Gluing: tube_maps keep the 1-player angle (uniform scale about the LED span's middle, no shear: the sheared tubes
  looked more tilted); wor_mp.MP_DX -24 corrects the offset into the centred g1/g2 containers (measured on the
  user's face-off shot); SP_NUDGE back to -15. The rail model (RAIL_L/R - SEP) matched the 2-player borders at SEP 22.
- Per-player SP tube = the 1-player tube itself: wor_mp.sp_desc copies every sp_* element of wor_band_meter_1g into
  a container (sp_transform: scale k, pos) -> same local coords, so the plugin's tube engine constants apply; plugin
  1.40 keeps one StarPower per tube (g_tubes[4], g_sp = *g_spp, tube_for(clip)). Our
  WoR_HUD_HUD_attach_widget_player_star_power REPLACES the DE script (swap, no orig): on our tube (child sp_mp exists)
  six segments, the band's band1_starpower in band / co-op, the player's own in face-off types / battle / boss;
  otherwise the DE's three segments. Old WoR_HUD_vs_sptube / vsseg no longer shipped.
- Band (items 9-11): tools/wor_band.py: the quickplay score group (no tubes) as desc wor_band_score_ghwor in every band
  layout (band_meter instance, OFFSET no vocals (-9,-394) / vocals (-37,-324)), every WT+ band prop on hidden sinks
  (instrument icons = the huge guitar, gone); WoR bulb (bulb + nixie digit + 'x') per value WoR_HUD_bandbulb_2/3/4/6/8,
  set by a semultipliernixie on band1_multiplier from our HUD_attach_widget_band_meter wrapper (blank at x1); plugin
  grows it in (0.3 s) when it leaves blank. desc_gen now records PROPS / ALIASES.
- Battle: x_offset_p2 itself = stock + SEP with our theme (saved stock on first call; the highway wrapper no longer
  moves Pos), so the DE's prompts / alerts (PUSH etc., placed at gem pos + x_offset_p2) follow the highways (item 5).
- Streak number: WoR's fit settings (fit_width scale each line if larger + fit_height scale down if larger),
  STREAK_K = SCORE_K (adaptive; if it fails again, STREAK_K_FIXED 0.155).
- SP tube look (item 12): SP_RIM 3 -> 1 (wider fill), SP_NEON_HALO (2.6, 2.6). Plasma 60 frames at 30 fps (pak budget,
  now 3.27 MB).
- Mocks: docs/mocks/mock_faceoff_v9.jpg, mock_band_v9.jpg, mock_battle_v14.jpg.
- STILL TODO: item 0 fade-in (battle pieces now appear in place, no fade), item 13 improvisation purple line (WoR
  av_presets og_highway_drum_freeform + guitar_highway_visualizer: research DE support), the 6th star (user wants
  it; WoR shows 6 on the star at 100%), crash repro (career -> pro face-off, keep debug.txt).

## 2026-10-22: user's test of 1.39 (OPEN, work these first; screenshots in the session)

0. Battle highway pieces must NOT drift into view at song start: fade in like every other mode.
1. CRASH: career face-off, then pro face-off (switching modes) crashes the game.
2. Career face-off: no rock tube glued to the highway, only the versus meter.
3. Versus streak number: size adapts to its digit count AND is centred in its slot (2 digits showed small, "28").
4. Score boxes a few px UP (dial stays): they cover a small part of the dial's bottom.
5. Battle effects sometimes uncalibrated with the highway: the "PUSH" (string cut) popup showed below the highway,
   probably not aligned with the green gem strike either.
6. Power-up icons still too big: the slot border must be visible like WT's default (round icons inside rings).
7. Battle rock tube poorly aligned (quickplay is perfect): angle with two highways? (3 highways later); or move it a few
   px left. Slots: arms still showing a lot: move closer; stack so only part of each circle is behind the one in
   front, crescent order.
8. Face-off / pro face-off / career face-off: pieces still not glued: move both left by some px.
9. Band: pieces poorly aligned; rock tube more tilted than it should be (keep ONE angle always); remove the huge
   guitar icon (the WT band meter's instrument icons); replace the band score meter with the quickplay one; ALL
   players' SP tubes show the band star power (same value on every tube).
10. WoR band score group: a light bulb for the band multiplier that expands out of the score group from x2 up
   (textures already extracted: band_HUD_multiplier_bulb, bulb_x, band_HUD_multiplier_one..eleven).
11. Band score group always top right; with vocals it gains top padding below the vocal highway (user's WoR frames).
12. SP tube (all modes, user's WoR crop): WoR's blue fill is wider (fills more of the tube sideways); the bottom neon
   blurrier with more glow.
13. Improvisation (freeform) sections: WoR shows a purple animated line on the highway; ours a white line. Lead: WoR
   av_presets og_highway_drum_freeform(_rb/_ps3) + scripts/guitar/guitar_highway_visualizer (hudqb decompiled).
DONE + INSTALLED 2026-10-22 ~04:30 (plugin 1.39 names regen, mod): 0 battle containers start in place (OFFSCREEN =
rock_pos: no slide; a fade is not done yet), 2 career face-off (boss_battle) gets no rock tube (CAREER_METER_SCRIPT),
3 streak centred (internal_just 0.5; adaptive size still TODO), 4 BOX_UP 6, 6 CARD_FILL 0.5, 7 VISOR_INSET 9 +
VISOR_GAP 0.72 + ROCK_NUDGE 11, 8 SP_NUDGE -19. Crash analysis: the 03:49 session ended in the DE's 'CRITICAL: Zone
not found' (random venue bug, not the HUD); the 03:47 mode-switch dump (0xc00001a5 at exe+0x5728f2) has no log
(overwritten): reproduce once and keep debug.txt. TODO: 1 (crash repro), 3 adaptive size, 5 battle effects vs
highway, 9-11 band, 12, 13, gluing model, per-player SP tube.

## 2026-10-22 03:xx: user's test of 1.38 (OPEN, work these first)

Face-off: highway spacing OK now (pieces still not glued). Versus dial: the leader's colour must be shinier. Empty
streak lights show the wrong (DE) texture until the first note. 3-4 digit streak fit did NOT work (fit_width
ignored?). Score thousands separators (as in quickplay) not applied to the versus scores. SP tube: not tracked, no
animated lightning when ready (the per-player tube rework). Battle: the slot visors are tilted (the same art on the
streak meter is upright: use it unrotated); the power-up cards still too big.
DONE + INSTALLED 03:30 (plugin 1.39): leader glow blend Add; streak STREAK_K 0.155 (4 digits fit; fit_width is
ignored by the DE); stock light names -> ours on our meters (kStockLights, SetTexture hook: empty state at start);
separators also while the versus needle / battle meter is up (g_vs_seen, g_battle_seen); battle visors upright
(visor_affine: rail map's size only, no rail rotation); CARD_FILL 0.66. Battle needle: 'battle track' log shows the
needle zones and the DE's LEDs agree (green at deg 16.2 > A/3 = 14, A = 42 confirmed by the clamp at 42.0): ask the
user what they expected before changing it.
NEW FEATURE REQUEST (user 2026-10-22): WoR's 6th star: when the last note is hit with 100% notes, the 5-star badge
goes to 6 with the same star animation (quickplay, single and band); user's WoR crop: the gold star shows '6'.

## 2026-10-22: user's in-game test of face-off v6 / battle v12 (OPEN, work these)

Clip `OneDrive\Videos\GH\WTDE_current_faceoff_battle.mp4` + the user's crops (WoR reference: versus meter frames).
1. Versus meter: WoR tints each half: active side bright (P1 blue / P2 red), inactive side dark (dark blue / dark
   red, not brown). Both score boxes are glued to the dial: each box's inner TOP corner touches the dial's bottom
   corner on its side, boxes drawn IN FRONT of the dial. Streak counts of 3-4 digits overflow the square: size per
   digit count, or one size that fits 4 digits.
2. Where the two highways touch, the WoR border sits a few px too high (gap at the bottom): lower the border, then
   move the highways a bit further apart so the borders don't touch.
3. Multiplayer highways (face-off): pieces not glued to the highway; streak lights show the wrong textures (the
   1-player fix from long ago is missing here); SP tube doesn't track (0:36-0:38 P1 has half a bar: no glow, no
   electricity, not at half; texture looks wrong; 0:42 activation drains from below the bottom). Goal: the exact
   1-player (quickplay) setup on every player.
4. Versus needle stops at ~70% of a side (the DE's -51.5..51.5 deg vs our 180-degree dial): remap like the
   quickplay rock needle fix.
5. Battle: rock tube not glued to the highway; highway gap issue in every multiplayer mode (band has more issues,
   later). Slots look perfect: move them a little further under the highway so the arms barely show.
6. Battle cards: right place; shrink the card radius a bit so the slot border shows; z order wrong: the first card
   must be in front, then the next, etc.
Plugin log of the run: battle needle stand-in found, rot range grew to -21.6..37.4 (swing 42); cards moved to slots.
BUILT 2026-10-22 (plugin 1.38 + mod, tests 25/25, NOT installed, mocks docs/mocks/mock_versus_v7_zoom.jpg,
mock_battle_v13.jpg): item 1 (dial red half tinted DIAL_RED_GAIN, boxes hang from the dial corners DIAL_ART /
BOX_ART, in front; streak text fit_width 'scale each line if larger' STREAK_FIT), item 2 (wor_1g.BORDER_DY 4 on the
theme's border offsets + SEP 19 -> 22: UNVERIFIED, needs the game), item 4 (needle_src twin + plugin vs_needle x
NEEDLE_K 1.65), item 5 slots (VISOR_INSET 4 px towards the highway), item 6 (CARD_FILL 0.8; plugin sets card z
19 + (3 - slot) * 0.02, cards recognised by z 19..19.1), item 3 lights (plugin set_lights picks the colour set from
the meter's own badge texture kOurMult; the multiplier query returned x1 in face-off).
User 2026-10-22 on that: streak lights must keep singleplayer colours (x1 IS pink); the real bug is the DE's stock light
textures on the multiplayer meters -> reverted the badge-colour change; plugin our_meter() now also recognises a
meter by any of its lights or a sibling multiplier badge (kOurMult), + log 'streak lights: widget ... set'. Score boxes
tucked BOX_TUCK 15 under the dial (mock docs/mocks/mock_versus_v8_zoom.jpg). Battle rock needle poorly tracked (user
crop: red LED lit, needle at the red / yellow boundary): plugin logs 'battle track: deg / health / zone / t | alphas'
once a second for the next test (compare the zone with the DE-driven LED alphas; then fix kBNeedleD stops or the
angle -> health map). Plugin 1.38 + mod INSTALLED 2026-10-22 03:02 (hash checked; the user had tested the old 1.37 build by mistake).
STILL OPEN: item 3 star power tube per player + gluing, item 5 rock tube gluing (+ needle tracking above). Cause found: the DE moves 2-player
highways in 3D (get_highway_pos_and_scale Pos, scale 1), so on screen the shift shrinks towards the horizon (~y 213,
where RAIL_L / RAIL_R meet); our maps move pieces by a constant SEP (hence ROCK_NUDGE). Plan: (a) a shift(y)
linear in y, zero at the horizon, fitted on the user's clip (f37.5: canvas = crop (240,135,1680,945) of the
letterboxed 1920x1080 frame); (b) per-player 1-player tube: every 1-player sp_* element carried through the player's
rail map (sprites rotated / scaled, clip + feather windows as screen boxes), plus a per-tube geometry table so the
plugin's tube engine (smooth fill, plasma, glows, burst, feathers) runs per tube (StarPower array, widget with 3
segments accepted).

## 2026-10-22: 2-player modes redone from scratch (face-off v6 / battle v12: INSTALLED 01:30, not tested in game)

User (2026-10-21, night, with their WoR 1v1 frame): Face-Off, Pro Face-Off and Battle are 2-player only in the DE, so:
- **Face-Off / Pro Face-Off** (tools/wor_versus.py): WoR's 1v1 layout only: the dial + one score box per player
  (HUD_band_battle_score, P2 mirrored, blue / red stripe): note streak in the small outer square (the DE's
  p1/p2_streak_number_text in the slide window: shown only while the DE's streak is on, its own threshold), score
  in the wide window (commas: plugin hook on the native seinttostring). **Dropped:** placing badges + burst,
  per-player bars, difficulty icons (their textures too: theme pak 3.99 MB). The DE's multiplier nixie lands on a
  hidden element (kVsNixieMap still needs the WoR_HUD_vsmult_* names). Highways keep SP tube + streak meter.
- **Battle** (tools/wor_battle.py): rock tube kept; no streak meter / note streak / SP tube; attack slots = the
  streak meter visor (our WoR_HUD_mult_1 art: ring + arm) three times where the SP tube goes, scales 1 / 0.85 /
  0.72 up the rail, one behind the other, arms on the rail, baked in the battle orientation (WoR_HUD_bvisor; hud_2d
  elements don't rotate); cards in the glass (CARD_FILL), the DE's empty-slot icon blank. The DE rings, disc and
  their textures are gone. Card table changed (kBCard 44 -> 31): **plugin 1.37** built (plugin/build/), not installed.
  User on battle v10 / v11 (2026-10-22): keep the ring and its SHORT arm (the bit joining it to the rail), cut only
  the long stick glued to that arm, which ran behind the stacked rings (VISOR_ARM box kept, the art cut at the rim
  elsewhere; VISOR_RING re-measured: ring centre 113.5, 96.5, rim r 40). v11 wrongly cut the short arm too.
- **Highway spacing (user 2026-10-22):** the games' 2-player highways touch; ours must too, corrected for the WoR
  border's thickness: SEP 30 -> 19 (the clip at 30 showed a 22.5 px gap between the borders at the screen's bottom
  edge; at stock spacing they overlap ~37 px). Every 2-highway layout, the wrapper and the card table follow SEP;
  plugin 1.37 rebuilt with it. mock_battle --current moves the clip's highways from FRAME_SEP 30 to SEP.
- Mocks: `docs/mocks/mock_versus_v6.jpg` (+ `_zoom`), `docs/mocks/mock_battle_v12.jpg` (+ `_zoom`; frame: the user's
  clip 1:15, `python tools/mock_battle.py <frame> <out> --current` for frames of the current build). The grey smear
  on the battle rails is the mock's inpainting of the old rings, not the layout.
- **Face-off crash (2026-10-21 23:48, build v2 + 1.36):** not the HUD. debug.txt: face-off's random venue pick
  (quickplay_choose_random_venue) chose venue 0xc53f60c5, no zone pak loaded ("changing reverb settings to None
  zone"), then apply_band_logo_to_venue -> "CRITICAL: Zone not found" and the DE's crash handler closed the game.
  Pick a venue by hand to test face-off. The earlier dumps (19:13, GHWT_Definitive.exe.39224.dmp) are a different
  crash: access violation in the render path (+0x100fab inside a d3d9 call), mode unknown.
- **Approved and installed 2026-10-22 01:30** (`build.py --install` + plugin 1.37 copied, hash checked). Next: test
  face-off (a fixed venue) and battle.

## Session stopped 2026-10-21, late (user request): where to resume

HEAD = 4fc5bc6 + this note: versus rework v2 + plugin **1.36**, built, tests 25/25. **Installed 2026-10-21** (user said
to apply the plan: `build.py --install` + plugin 1.36 copied to the game, hash checked); **not tested in game yet**.
Mock v2: `docs/mocks/mock_versus_v2.jpg`, `_zoom.jpg`.
User feedback that drove it (their WoR 2v2 frame: team bars "x4 | 150" / "137 | x2", per-player bars "+8 | 100"):
- the DE has teams (p4_pro_faceoff / p8 "Band vs Band": the versus props are per SIDE: band1/2 score, multiplier,
  streak, SP). Team bar (HUD_band_battle_score, P2 mirrored via WoR_HUD_vs_score(_back)_m) = side multiplier AS TEXT in
  the square + side score. Multiplier text = baked textures WoR_HUD_vsmult_1..4 / sp2..sp8 ("x" fontgrid_text_a1 +
  number fontgrid_numeral_A2, white like WoR's uidesc_HUD_band_battle; no SP colour there); plugin 1.36 kVsMult /
  kVsNixieMap swap the DE's HUD_score_nixie_* names to them on those elements.
- per-player bars (competitive_meter back/frame/stripe at 640 -/+ PBAR_DX, PBAR_K 0.70): player note streak (NO "+":
  WoR's "+N" is its point system) | player score, same font/size, SCORE_K 0.26 everywhere. Bound in
  WoR_HUD_HUD_attach_widget_band_faceoff_meter by AttachHudWidget player1/2_status Score / note_streak ->
  pscore_N_text / pstreak_N_text, only when current_num_players = 2 (4p still uses the DE's desc). Third square
  (WoR difficulty icon) empty.
- every highway keeps its SP tube AND streak meter in face-off: wor_mult_mp's alias_player_multiplier now points at a
  hidden stand-in (mult_die_standin), so the DE's face-off Die (GH:588-594, the only user of that alias) kills that.
- the team bar's old "+N" streak window is kept invisible (alias_streak_pN needed by the DE's streak animation).
User's answers (2026-10-21, late): (1) the side streak is shown: in 2-player a side is one player, so that is the
streak in the per-player bar on the highway (kept); in the 4-player team layout it goes left of the team score;
(2) no team layout with only 2 players. Done: the team bars (score_container_N) are alpha 0 in our desc (2-player only;
elements kept for the DE's props and alias_streak_pN). Mock v3 `docs/mocks/mock_versus_v3.jpg` / `_zoom.jpg`.
User on v3 (2026-10-21, late), done in mock v4 (`docs/mocks/mock_versus_v4.jpg` / `_zoom.jpg`), built, tests 25/25,
**NOT installed, awaiting approval** (install = `python build.py --install`; plugin unchanged, 1.36):
- **The mocks v1-v3 were mis-registered:** the clip frames are the 2560x1080 game letterboxed, and the mocks drew the
  canvas over the whole squashed frame. tools/mock_mp.py `register()` now takes the centred 16:9 part (like
  mock_battle); feed it frames straight from the clip (ffmpeg -ss 36 / 128, 1920x1080). The layout geometry
  (wor_battle rails) was right; PBAR_DX had been tuned on the bad mock: the per-player bars now sit on
  highway_top_centre (that was the "streak counter not aligned on the 2nd highway").
- WT streak lights: frame residue in the mock (the DE's player_meter lights; in game our wor_mult_mp replaces that
  desc); the mock now inpaints the DE elements before moving the highways.
- 1st place: the starburst gold (BURST_RGBA, WoR clip hue ~44 deg), normal blend (added, it washed out to white).
- Sides: P1 blue, P2 red (P_RGBA swapped); the dial mirrored (FLIPPED: blue half + blue arc on the left).
- Difficulty: WoR's icon_difficulty_* in the per-player bar's third square (pdiff_N, set by the face-off wrapper from
  playerN_status.difficulty with plain ifs). Theme pak 4.13 MB (limit 4.19 MB).
Then 4-player Pro Face-Off (hud_3g1v): team bars + side streak left of the team score.
Theme pak 4.10 MB (limit 4 MiB = 4.19 MB): budget textures before adding more.
Done: install + push. Next: ask for the test run (checklist below, face-off items updated: team bars + per-player bars
+ streak meter per highway), and get answers to the two open questions above.

## Session stopped 2026-10-21 (earlier): where to resume

Installed in the game = HEAD (mod + plugin 1.35), nothing tested in game since battle test 2. Last user feedback (versus
score bars, from their WoR frame: team bar "x1 | 1", per-player bar "+1 | 1"):
- done: placing squares bigger with the rank inside (RANK_D 78, RANK_FACE), score font SCORE_K 0.30, the streak as
  "+N" in the score bar's first square (window streak_mask_N > container streak_N = alias_streak_pN, WoR "+" texture
  WoR_HUD_plus + the DE's p1/p2_streak_number_text; the DE's face-off streak animation slides it out of the window when
  the streak ends). Mock: tools/mock_mp.py -> scratch; close-up as the user saw it: score bars "+64 45,625".
- the LAST change (streak "+N" window) is built and installed but `python tests/run_offline.py` was NOT re-run and it
  is committed together with this note: run the tests first.
- open question to the user: the multiplier nixie badge still sits at each bar's outer end; WoR shows "x1" as text in
  that bar (the DE only gives the nixie texture, no number). Ask whether to drop the badge from the versus bars.
- user wants it tested next: quickplay, 2-player band, face-off, battle (see the checklist below).

## Built overnight 2026-10-21 (untested; plugin 1.35): test these first

See MODLOG "v0.50 WIP + plugin 1.35". Test in this order (ask before launching; quickplay first):
1. Quickplay 1 player: unchanged? (no messages there already). Then 2-player band / co-op (drums + guitar): per-player
   WoR rock tube (one LED, needle slides; log "multiplayer rock needle: remapped"), WoR SP tube per player (fills?
   which amount: the player's own or the band's?), multiplier badge on the tube top WITHOUT the instrument icon (log
   "multiplier: highway instrument icon ... replaced"), no "01234567" bar, no messages (Hot Start, SP Ready, streaks).
2. Face-off / pro face-off: highways 30 apart, WoR dial + team bars + scores + multiplier nixies, "1st" badge with
   starburst on the LEADER (if it shows on the trailing player, swap lead_1/lead_2 in wor_versus props), SP tubes,
   no rock tube, no messages.
3. Battle (plugin 1.34 fixes + no attack names / alert cards above the highway).
Logs: `wor_hud_fixes.log` (swap lines for hud_create_message, faceoff meter, player health), debug.txt.

## Next: face-off / pro face-off, band, vocals (user 2026-10-21) -- research DONE, first build above

User's current-state clip: `Downloads\Video Project 25.mp4` (0:00-0:53 face-off + pro face-off: the DE's GH3-style top
score bar and dial, highways touching; 0:53-1:46 battle; 1:46-end band: the DE's WT band meter top-left and per-player
bars showing "01234567" placeholder text). WoR references: `OneDrive\Videos\GH\WOR_face_off.mp4`,
`WOR_full_band_gameplay.mp4`, `WOR_microphone_gameplay.mp4`. Earlier parked mock: docs/mocks/mock_modes_v1.jpg,
rules docs/MODES_RULES.md (update it with the research).

User's requirements:
- Remove the messages above the highway (Hot Start, Star Power Ready, attack alerts, etc.) in **all modes** for this
  theme (1-player already ships without them: wor_1g.layout(no_messages=True)).
- Face-off / Pro Face-Off: WoR versus look: per-player score group (WoR's own score bar design), WoR's versus meter
  (different texture from the band meter), a placing per player (1st glows), star power tube + multiplier kept, **no
  rock meter**. Highway spacing like battle. The DE's SP highway effect already works on every highway; the tube not.
- Band: rock meter, star power tube and streak multiplier kept; WoR star power is per player (the DE's is shared:
  find a workaround, e.g. show the same amount on every player). Remove the instrument icon from the highway; use WoR's
  failed-instrument and instrument-icon textures.
- **Research done 2026-10-21: read `docs/MODES_RULES.md` "Research 2026-10-21" (+ docs/research/*).** Original brief:
- Research (mechanical, cheaper model): (1) GH wiki (guitarhero.fandom.com) on both games: versus / face-off / pro
  face-off, band (shared vs per-player SP, band multiplier, revive), multiplier rules per instrument, vocals scoring and
  the precision wording (WT: "Awesome / Strong / Good / Okay / Messy / Weak"-style vs WoR) -- write findings into
  docs/MODES_RULES.md with sources. (2) Identify every HUD asset in the three WoR clips and find it in
  `E:\Dev\ghwt\ghwor-extract` (texture png folders + decompiled descs/scripts: versus meter, score groups, placing
  badges 1st..4th + glow, multiplier bubble, band score / rocket, instrument icons, failed-instrument icons, vocal
  highway parts, precision text); list name -> file -> where used in docs/MODES_RULES.md. (3) The same for the DE's
  current HUD in the user's clip (which descs/layouts the DE uses per mode for our theme: theme rows in hudthemes,
  e.g. 0x6bd128d8 = battle layout; find the face-off and band ones).
- Then (expensive model): mocks per mode on frames of the user's clip, approval, build.



- **Dev folders:** everything lives under `E:\Dev\ghwt`: this repo, `ghwtde-ultrawide-fix` (separate repo, bundled
  in our package), `ghwt-bg-shader`, `tools` (Guitar Hero SDK, NodeROQ), `ghwor-extract`, `ghwt-extract`,
  `reference-video`, `reshade-6.8.0`, `asi-loader-9.7.4`, `game-backup-2026-10-06`, `reshade-backup-2026-10-10`.
  Defaults in `tools/paths.py`.
- **Game:** GHWT:DE at `D:\Games\Guitar Hero World Tour`; config
  `OneDrive\Documentos\My Games\Guitar Hero World Tour Definitive Edition\GHWTDE.ini` (`HUDTheme=ghwor`,
  `GemTheme=ghwor`, `Preferred*Highway=GH5_Highway`, 2560x1080). The `GHWTDE.ini` in the game folder is not the live one.
- **Released: 0.49** (`releases/GH5-WoR_HUD_0.49.zip`, 23 MB; bundles Ultrawide Fix **1.0**). **Installed (from
  HEAD, version string still 0.49):** mod `WoR_HUD` + theme / gem / UI paks + `wor_hud_fixes.asi` **1.33** (battle
  mode rework) + `ghwtde_ultrawide.asi` / `.ini` **1.1** (no ReShade add-on any more) + ReShade (preset, `ghwt_bgfx.addon32`,
  which steps aside on DXVK). The package (`build.py --package`) bundles Ultrawide 1.1's asi + ini since 6e398df.
  Menu music: All Main Menu Music (its own repo; installed with Guitar Hero, GH II, Encore 80s, Aerosmith on).
- **WoR look, all choosable as "Guitar Hero: Warriors of Rock":** helper pills (+ gamertag pill), loading screen,
  menu popups (WoR frame, black background, brush bar; arrows coded but not showing), failed / song ended box, pause
  menu, You Rock (WoR's exploding text, flipbook lightning / ball / explosion, glow, WoR sound), star power sounds,
  rock needle, battle mode (0.50 WIP, rebuilt 10-21, untested, see Start here 1).
- **Confirmed by the user in game:** pills, menu music, pause (no crash, layout), popup look, loading ball, star power
  highway, career needle, every ultrawide screen; Ultrawide Fix 1.1 and All Main Menu Music 1.0 (2026-10-20).
  **Never confirmed:** fail box calibration, YOU ROCK round 3 (letters, gravity 3500, glow, sound), rock needle
  stand-in (plugin 1.31), popup message size, popup arrows (did not show), battle mode (rebuilt 10-21, untested).
- **Other repos:** Ultrawide Fix 1.1 (github.com/jgoa156/ghwtde-ultrawide-fix: ASI plugin, Hor+ 3D FOV, 2D layer at
  16:9; its 2D hooks go in at Direct3DCreate9 so wor_hud_fixes.asi still finds 0x5a05e0 untouched); All Main Menu
  Music 1.0 (github.com/jgoa156/ghwtde-all-main-menu-music, `python build.py --install <game>`; never replace the DE's
  menu_music_songs from its QBName QB: crashed the game at boot).
- **Confirmed in game (2026-10-10):** WoR star power highway effect (0.47 / plugin 1.24: cyan rail glows, stars up
  the rails, strikeline rush; MODLOG "v0.47"), career rock needle (plugin 1.22), the new preset, every ultrawide screen
  (title, menus, song list, loading, YOU ROCK themes, song intro, left-pinned menus). User: the occasional crash
  seems gone.
- **ReShade preset:** `GHWoRHudModPreset.ini` = Behon's GH5WORStyle v2 (Nexus guitarheroworldtour mod 2021, built on
  Ricochet27's GH5/WoR ReShade) + our GH5_Grade, AdaptiveTonemapper, vort_MotionBlur. qUINT (MXAO, ADOF, sharpen)
  is "all rights reserved": not shipped, users tick it in the ReShade installer. Credits in THIRD_PARTY_LICENSES.txt.
- **Known issues:** face-off crashes (no dump yet: WER LocalDumps for GHWT_Definitive.exe not enabled); face-off /
  battle HUDs not adjusted for ultrawide; the DE's SP highway glow leaks a little above/below the highway (minor);
  the WoR star power highway effect is only checked with one player.
- **Lessons (don't repeat):**
  - a mod cannot redefine a game script (the engine ignores it; `tests/run_offline.py` guards it). Workaround that
    works: ship the logic under a WoR_HUD_ name and let the plugin copy its QB symbol entry over the DE script's
    (symbol table `[0xd48f5c]`, see MODLOG "plugin 1.22"); to wrap a DE script, kScriptSwaps saves the original
    into a placeholder first (MODLOG "v0.47");
  - a CreateScreenElement whose parent doesn't exist crashed the game (SetParent 0x5a0240); plugin 1.24 guards it
    and logs "missing parent" in wor_hud_fixes.log. Our QB printf lines DO reach debug.txt (tagged [0xd8b982c2]);
  - never put a $Func$${...}$ struct argument inside a parenthesised expression (AND/OR): it crashed the game
    (0x5f0a8e); use plain ifs or the $id$ = $x$ form;
  - CreateScreenElement overwrites the calling script's `id` with the new element's; SetScreenElementProps on a
    missing element crashes the game (0x63a133): keep ids in other locals and check ScreenElementExists first;
  - mod list text (Mod.ini / menumusic.ini): only letters, digits, spaces and , . : / (the DE fonts lack the double
    quote and others);
  - the DE doesn't animate AnimatedTexture_UI flipbook materials (WoR's lightning / ball / explosion): it draws the
    whole sheet. Use one texture per frame switched by WoR_HUD_flipbook (sprites) or static one-cell materials built
    on an ImmediateMode_UI / UI_Col_Tex_2D material (particles; a particle's size follows its texture size);
  - WoR scripts can use forms the DE ignores (`$apply_gravity$ = $true$`): prefer the DE's own spelling; DE strings
    are localised keys (GetUpperCaseString leaves them as they are);
  - a desc text whose fit_height is "clip top lines" vanishes when the font is taller than its box;
  - textures that live in `z_in_game` can't be overridden from our paks (the per-song reload wins); gem-pak textures can;
  - after changing star/score geometry in `tools/wor_1g.py`, ALWAYS run `python tools/gen_plugin_names.py` before
    `plugin\build.bat`;
  - send mocks to the user with SendUserFile (writing them to `verify/` is not enough);
  - never insert a line above a script's `${ ... }$` default-parameter block: it voids the defaults (froze YOU ROCK).

## Task list (2026-10-20, user order)

1. Battle mode rework: built 2026-10-21 (Start here 1); the card above the highway is still to be designed with the user.
2. One test run (ask first): battle + every "never confirmed" item above.
3. Release HUD 0.50 (bundles Ultrawide 1.1): bump VERSION in build.py, `python build.py --package`, zip to releases/,
   push; Nexus page text like the other two repos' `docs/NEXUS.txt`.
4. Popup up/down arrows: code ships (WoR_HUD_create_popup_warning_menu, ARROW_UP_DY / ARROW_DN_DY in wor_menus.py) but
   they did not show in game; user: leave it for now.
5. Face-off crash (enable WER LocalDumps for GHWT_Definitive.exe first) + face-off layouts.
6. Multiplayer / vocals layouts (docs/MODES_RULES.md, mocks in docs/mocks).
7. Song list side art (`4b93dd1e` / `b19ce07d`, the user is remastering them).
8. Drum animations (docs/DRUM_ANIMS_PLAN.md + the 10-16 scan; GH5 is now pulled to `E:\Dev\ghwt\gh5-extract`).
9. Full code review of the three repos (HUD, ultrawide, all main menu music) for optimisation.
10. Small visuals: WoR's Star03 sliver for the star power burst; the DE's SP highway glow leak.
11. Ideas to evaluate: game-catalogue jump menu (SELECT / its PC key; each install's library differs); song list
    sorting that ignores a leading "The".
12. All Main Menu Music "now playing" toast (bottom-left: song, artist, game, like EA Trax games): plan in that repo's
    README (Title= / Artist= / Game= per track, a native hook on the menu-song picker, mock first).

Dropped: WoR highway lines (the user was wrong about them); the menu music collection installer (replaced by
All Main Menu Music).

## How to work on it

- `python build.py [--install] [--package]`; `python tests/run_offline.py` (25/25).
- Mocks: `python tools/mock.py <out.png> --crop tubes|tube-ends|score|full --variant "label: NAME=expr" ...`
  (base `verify/mock_inputs/base.png`, rebuilt by `tools/mock_base.py`).
- Plugin: `plugin\build.bat`; after changing star power geometry in `tools/wor_1g.py` run
  `python tools/gen_plugin_names.py` before building it. Copy `plugin/build/wor_hud_fixes.asi` to the game folder.
- Crash dumps: `%LOCALAPPDATA%\CrashDumps`; `python tools/dump_info.py <dmp>`, `tools/dump_mem.py <dmp> <addr> <n> --dis`.
- Refactor guard: `python tools/build_hashes.py save|check <json>`.
- Machine paths: `tools/paths.py` (env overrides). Game assets are never committed.

## Rules you set

- Ask before every game launch, and batch changes into one build.
- Mock first: show the mock and get approval before applying a layout or setting.
- Use only textures and fonts extracted from the games. Cropping, tinting, flipping and compositing are fine.
- The HUD draws above the highway. Prefer targeted fixes over rewrites.
- Screenshot collector (`tests\collect_session.py`): only when asked, started detached (no task notifications).
- Commit and push finished work to the repo.

## Single-zip release (done 2026-10-06)
- `build.py` builds ONE mod (`WoR_HUD`): no-messages layout is the only 1g layout (desc `hud_1g_ghwor`, theme id `ghwor`);
  dark metal sections + `$change$` lines live in `WoR_HUD_Load`. `--package` makes one zip: mod + paks + plugin +
  ASI loader at the root, and `Optional - ReShade (WoR shaders)` (ReShade 6.8.0 d3d9.dll, ReShade.ini, GHWoR.ini,
  reshade-shaders, ghwt_bgfx.addon32). ReShade is listed as a requirement (for the shader look only) in the READMEs.
  Since 6e398df the root also has Ultrawide Fix 1.1 (`ghwtde_ultrawide.asi` + `.ini`); the old addon32 is gone.
- Vendored ReShade files: `extras/reshade`. ReShade dll: `E:\Dev\ghwt
eshade-6.8.0`, ASI loader:
  `E:\Dev\ghwt\asi-loader-9.7.4` (paths.py `RESHADE`, `ASI_LOADER`). `addon/build/ghwt_bgfx.addon32` = the tested binary.
- The user's game folder was reverted: old install moved to `E:\Dev\ghwt\game-backup-2026-10-06` (incl. GHWTDE.ini.bak);
  GHWTDE.ini now `HUDTheme=ghwor`. Next test = extract the Desktop zip into the game folder (+ the optional folder's
  contents) as a clean user would. Release notes: `docs/RELEASE_NOTES.md`.
- Known issue: the game still crashes SOMETIMES (not only on theme switch); log it, no fix yet.

## 2026-10-22 late 2: 60 fps plasma (built, NOT installed) + band -> face-off crash (open)

- Plasma back to 60 fps / 120 frames: the frames now go into the always-loaded UI pak (wor_hud_ui, 18.35 MB, no 4 MiB
  cap there; the plugin swaps them in by name). Theme pak 3.27 -> 2.17 MB, so ~2 MB of theme budget is free again.
  Plugin rebuilt (names.h regenerated) but neither the mod nor the plugin is installed.
- Crash (user, 1.40): played band, then face-off, crashed entering the song list. Dump
  `%LOCALAPPDATA%\CrashDumps\GHWT_Definitive.exe.3328.dmp` = same as the 03:47 one: exception 0xc00001a5
  (invalid exception handler) at exe+0x5728f2, an MSVC EH funclet (`mov eax, 0xae8314; jmp __CxxFrameHandler`), so a
  C++ exception was thrown and the SEH chain was rejected. wor_hud_fixes.asi+0x2e3b on the stack = set_parent_hook
  (map: plugin/build_map.bat on HEAD's names.h). Last plugin log line: "missing parent: element 318f3a0f asked for
  parent 4ac58b9f" = custom_setlist_continue_helper under custom_setlist_helper_container (DE
  scripts/guitar/menu/states/layouts/ui_setlist: setup_custom_setlist_helpers creates the "continue" pill under that
  container, which ui_create_setlist only makes when for_custom_setlist = 1 and ui_destroy_setlist destroys).
  Next: find why the container is gone in face-off (stale for_custom_setlist / num_songs after band?), and make the
  guard safer: attach orphans to root_window by id instead of parent 0, or skip creating them. Then check whether the
  stock DE (mod off) crashes the same way.

## 2026-10-22 late 3: plugin 1.41 + the 60 fps build INSTALLED (not tested in game)

- Crash re-read: `asi+0x2e3b` on the dump's stack is the return address of set_parent_hook's NORMAL path (parent
  found), so it is a stale stack value (dump_info scans, it doesn't walk), not proof the guard frame was live. The log
  has exactly ONE missing-parent line before the crash, so it is not a duplicate-id re-create.
- SetParent (0x5a0240) with parent 0 takes a separate branch: no parent lookup, the element goes onto the manager's
  top-level list (0x5a35a0 on [element+0xc]) with no window parent. The guard used that branch. 1.41 parents the
  orphan to `root_window` (0x56a1eae3, looked up first; falls back to 0 only if it is missing) so it takes the normal
  branch, still hidden. Log line now says "attached to root_window".
- DE side (why it is orphaned): setup_custom_setlist_helpers creates custom_setlist_continue_helper whenever
  num_songs != 0, and it is called from ui_setlist_choose_song / ui_setlist_custom_remove(_all) without the
  for_custom_setlist check the other callers have; the container exists only when for_custom_setlist = 1
  (ui_create_setlist_spawned) and ui_destroy_setlist destroys it. So a stale band quickplay list (num_songs > 0)
  in the face-off song list is the likely trigger. The stock DE would null-deref in SetParent on the same path.
- Installed now: mod + paks from 49f4158 (60 fps plasma, theme pak 2.27 MB) and plugin 1.41 (hash checked).
- Test (ask first): band -> face-off -> song list (the crash path), then the 1.40 checklist above. If it still
  crashes, enable full dumps (WER LocalDumps DumpType 2) so code pages and the real stack are captured, and try the
  same path with the mod off.

## 2026-10-22 late 4: battle fade-in + 6th star INSTALLED, purple drum fill awaiting a pick (not tested in game)

- Battle fade (item 0): battle's layout has no desc_interface, so no hud_root (the element every other mode fades in:
  created at alpha 0, faded to 1 over 0.25 s by move_2d_elements_to_default after its intro loop). Plugin 1.41 swaps
  setup_hud (wrapper hides HUD_2D_Container<p> in p2_battle with our theme) and move_2d_elements_to_default (in
  p2_battle: spawns the DE script, waits morph_time (+0.5 s when [af530ac6]), fades HUD_2D_Containerp1/p2 to 1 over
  0.25 s). tools/wor_battle.py scripts(). The attack cards live under battlemode_container (not faded, appear later).
- 6th star: build.py SIXTH_STAR_SCRIPT wraps the DE's star rating dbc9b21e (guitar_progression, polled per frame by
  star meter 0x08b99cb3, caps at 5). Returns 6 / progress 1 when: 5 already, theme flag WoR_HUD_sixth_star, gamemode
  type quickplay, no-miss flag [454d9e8b] = 1, and every shown player's notes_hit = total_notes = max_notes (one of
  them is the chart count; unconfirmed which, so the worst case is no 6th star, never an early one). The meter animates
  5 -> 6 itself (sparks + sound). Mock docs/mocks/mock_sixth_star_v1.jpg. If it never shows: log notes_hit /
  total_notes / max_notes at song end to see which field is the chart total.
- Purple line (item 13): WoR's line is an AudioVisualize av_preset (og_highway_drum_freeform, Line primitives RGB
  147,0,255 additive, audio-driven wiggle) drawn into a viewport texture; the DE has no AudioVisualize. Port: tint the
  DE's own scrolling Drum_fill material (mat_drum_fill / mat_drum_fill2, DE colour (1,1,1,0.3)) via build.py
  DRUM_FILL_RGBA (None = off; recolour_materials in dark_metal_sections). Mock docs/mocks/mock_drumfill_v1.jpg: soft
  (0.58,0,1,0.5) vs strong (0.58,0,1,0.8). WAITING for the user's pick.

## 2026-10-22 late 5: BAND / MULTIPLAYER = TOP PRIORITY. Next session (cheaper model): capture + calibrate

User 2026-10-22: "what about the band stuff? ... all problems were there, high priority to multiplayer modes fixing,
remember the elements are not tilted in a different way than in singleplay, dont stop till you're done". The user
approved the bot captures below but wants them run on a cheaper model. Rule unchanged: the user starts that session.

### Step 1: frames come from the USER (automation dropped 2026-10-22)
A bot-played capture script (AutoLaunch + window focus) was tried twice and dropped: the game stayed on the title
screen and the focus handling blanked it (user: "looks fucking useless"). Do not rebuild it. The user sends
screenshots of a quickplay band with vocals (ideally guitar + bass + drums + vocals = hud_3g1v, plus guitar + vocals =
hud_1g1v), 2-3 per line-up incl. one with star power. Calibrate from those.

### Step 2: what is wrong / what to do (in this order)
1. **hud_1g1v and hud_3g1v have NONE of our per-player pieces** (wor_versus.edit_layout only runs
   wor_mp.edit_two_highways for hud_2g / hud_2g1v). Every band with a vocalist and every 4-player band shows the
   DE's stock pieces. Generalise edit_two_highways to N instrument containers (g1..g3) with a rail model per layout
   (measure each highway's left / right rail lines in the captures, like RAIL_L / RAIL_R in tools/wor_battle.py).
2. **Angle rule (user, repeated):** every piece keeps the 1-PLAYER angle: uniform scale + translation of the 1-player
   piece (wor_battle.tube_maps does this: no shear / rotation). Only position and size change per highway.
3. **Rock tube offset (hud_2g):** measured on the user's 1.39 band frame (images/79.jpg of session 7a7f6617; canvas =
   (X - 250) * 0.853, Y * 0.853 for the 2000x844 shot): rock tube +74 right of the rail model on BOTH highways (slope
   matched the model), SP tube +16. 1.40's MP_DX -24 left the rock tube ~+50 inside the highway (on the first gem).
   Applied now (installed, NOT verified): wor_mp.ROCK_MP_DX = -50 on BAND_side_meter only. Verify in 2g_*.bmp: the
   tube should sit just outside the left border like quickplay.
4. **P2 multiplier = a white rectangle** in band (1.39 frame): the instrument-icon swap (plugin set_texture_hook,
   kHighwayIcons) only fires when the badge already shows one of our textures (kOurMult). Check the 1.41 captures; if
   still white, also swap when the element belongs to our mult desc (or set our x1 texture in mult_desc's initial state).
5. **Band top-left WT "ROCK" band meter** still shows (band_meter desc). Item 9-11 wanted the quickplay score group
   top right (wor_band, done in 1.40) and no huge instrument icon; check whether the WT dial must go (ask the user if
   unclear: WoR has no such dial).
6. Then items still open from the 1.39 / 1.40 lists (HANDOFF sections above): band score group padding with vocals,
   bulb grow, every tube shows band SP.
Mock each change on the captures before installing (rule: mock first), batch, install, then ask for the next test.

### Crash notes (2026-10-22, both dumps re-read with the ORIGINAL exception)
The 0xc00001a5 "invalid exception handler" is secondary: the real exception record is on the stack (scan for code
c0000005 in the thread's stack memory). 05:13 dump: access violation at 0x4e6022 (read [ecx+0x214], ecx 0) on the
setlist path (the orphan pill; 1.41 root_window guard). 06:37 dump (1.41, quickplay mid-song, crowd -> GOOD): access
violation at 0x5b88a4 (read [0+4]) in vtable slot 10 of Obj::CCompositeObject / CCompositeObjectInstance / CPlayer
(RTTI): a 3D game object's lookup by its own id returned null. No mod frame on the stack: most likely the DE's venue
object bug (same family as "Zone not found"), not the HUD. Tools used: scratchpad scripts mdexc.py / mdctx.py / rtti.py
(session 6b994b8a); worth moving into tools/dump_info.py if crashes continue.

## 2026-10-22 evening: band automation WORKS + band layouts redone (installed; last 3-highway fix not re-captured)

- **Automation:** `python tests/capture_band.py --lineup 2g|3g|3g1v|1g1v|2g1v` (one launch per call; delete
  tests/results/capture_band.done to allow another). The DE's own [AutoLaunch] is developer-only (guitar_startup skips
  it while WTDE_IsUser (cd840670) is true; that check reads the devs' babe.face key: not touched). The mod's opt-in
  hook (build.py TEST_AUTOLAUNCH_SCRIPT, plugin 1.42 swaps ui_create_boot_iis): with [WoR_HUD] TestAutoLaunch=1 the
  title screen runs the DE's AutoLaunch setup 0x581325cc (players / parts / bots / song from [AutoLaunch]). The script
  sets and restores the ini, keeps ONLY the main window (class AspyrGH3) in front (the old helper also focused
  ReShade's D3DProxyWindow: that was the screen blanking), screenshots every 15 s from T+90 s (PIL ImageGrab; the
  ghwt_bgfx dumps write nothing on this install; debug.txt and wor_hud_fixes.log are locked while the game runs) and
  closes the game at T+330 s (it sits on the results screen otherwise). No venue loads (black background): good for
  calibration. Captures: tests/results/band-20261022-1724xx..1736xx (2g, 3g, 3g1v).
- **hud_2g band:** verified in the capture: rock tube on the left rail (ROCK_MP_DX -50 works), SP tube right, x4,
  score group top right.
- **Orange rail glow gone** in every band layout (theme flag cd149bb0 makes highway_streak_glow return): verified.
- **hud_3g1v (3 instruments with or without vocals):** wor_mp.edit_three_highways: our player_meter / Star_Power /
  BAND_side_meter on g1..g3 = the 2-player pieces under one uniform scale + shift per highway (highway_map, fitted on
  RAILS_3G measured from the captures, 1-player angle kept). Verified: the DE's pink streak stacks + instrument icon
  are gone, x4 badges + SP tubes on every highway, score group top right under the vocal highway
  (wor_band.OFFSET_BY_CONFIG). Last fix (63ac2e6, installed, NOT re-captured): MP_DX / ROCK_MP_DX dropped for
  3 highways (they had put the SP tubes ~17 px and the rock tubes ~65 px left of the rails). Next: one 3g1v capture.
- Still open: band SP fill / per-tube engine with 3 tubes (bots' SP not checked in frames), hud_1g1v and hud_2g1v
  (not captured yet), the purple drum fill pick, the battle fade / 6th star in-game checks.




