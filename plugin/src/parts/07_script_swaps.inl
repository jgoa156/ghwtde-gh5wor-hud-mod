// Fix 12 and the QB script swaps (find_symbol / copy_symbol).
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	// ---- Fix 12, career rock needle (1.22): the DE's script 0x97e11003 ("no side meter in this game mode") is true in
	// p1_career, so single-player career never attached the health widget to our sliding needle. A mod can't redefine a
	// DE script, so the mod ships the same logic as WoR_HUD_career_side_meter (p1_career is a normal mode while the HUD
	// theme has the WoR_HUD_career_meter flag) and, once the mod's QB is loaded, 0x97e11003's symbol entry takes that
	// script's type and data. QB symbol table: [kSymbolTable] -> buckets[checksum & 0x7fff], entry +2 type (7 = script),
	// +4 checksum, +0xc value, +0x10 next (lookups in RunScript 0x4f1c20 and 0x4446bb).
	constexpr uintptr_t kSymbolTable = 0xd48f5c;
	bool g_script_swaps_done = false;

	// Script swaps, done once the mod's QB is loaded: `target` (a DE script) takes the type and data of `with` (a mod
	// script); when `save_to` is set, the DE script's own data first moves there, so the mod's wrapper can still call it.
	struct ScriptSwap { uint32_t target, with, save_to; const char *what; };
	const ScriptSwap kScriptSwaps[] = {
		// Fix 12 (1.22): rock needle in single-player career
		{ 0x97e11003, 0x82d6743f /* wor_hud_career_side_meter */, 0,
		  "career rock needle: 0x97e11003 now runs WoR_HUD_career_side_meter (side meter in p1_career with the WoR theme)" },
		// Fix 13 (1.23): WoR's highway star power effect (DE port 0x68e7427a, never spawned by the DE), started and
		// faded out by wrappers around the star power on / off sound scripts, which still run afterwards
		{ 0xdf84b375 /* GH_Star_Power_Verb_On */, 0xd4b7e2cc /* wor_hud_sp_verb_on */, 0x9c4c4383 /* _orig */,
		  "star power highway: GH_Star_Power_Verb_On wrapped (WoR highway effect on)" },
		{ 0x4cb84f65 /* GH_Star_Power_Verb_Off */, 0xfe0e771c /* wor_hud_sp_verb_off */, 0x3ac324fb /* _orig */,
		  "star power highway: GH_Star_Power_Verb_Off wrapped (WoR highway effect off)" },
		// 1.28: rock needle on the WoR LED art (our copy of the DE's needle path script, WoR theme only)
		// (1.28's needle swap of 0x3205f550 froze the game at the first song, 2026-10-11: disabled until understood)
		// 1.32: battle attack cards into the WoR slots (tools/wor_battle.py; wrapper moves guitar_battle's card offsets)
		{ 0xeeec662a /* create_battle_alert_frames */, 0xe44057a9 /* wor_hud_create_battle_alert_frames */, 0x88ff56b0 /* _orig */,
		  "battle: create_battle_alert_frames wrapped (attack cards in the WoR slots)" },
		// 1.49: the attack cards placed, sized and layered by script after guitar_battle's own morphs (tools/wor_battle.py
		// WoR_HUD_battlecards_place; the plugin's card matching never saw a card in the DE: 2026-10-23 logs)
		{ 0x741a2d86 /* update_battlecards_add */, 0x63cf0495 /* wor_hud_update_battlecards_add */, 0xab3df14a /* _orig */,
		  "battle: update_battlecards_add wrapped (cards in the WoR slots)" },
		{ 0xfaec1566 /* update_battlecards_remove */, 0x5673b1e8 /* wor_hud_update_battlecards_remove */, 0xeea6ae5e /* _orig */,
		  "battle: update_battlecards_remove wrapped (cards in the WoR slots)" },
		// 1.33: battle highways further apart with the WoR theme (wrapper moves the Pos the DE script returns)
		{ 0x214c3209 /* get_highway_pos_and_scale */, 0x8dd39687 /* wor_hud_get_highway_pos_and_scale */, 0x739598f1 /* _orig */,
		  "battle: get_highway_pos_and_scale wrapped (highways apart in battle)" },
		// 2.21 (user 2026-12-03): the 3 narrowed (K3) highways' border leans like the highway again (tools/wor_battle.py
		// WoR_HUD_generate_pos_table: sidebar_angle with the horizontal part x K3)
		{ 0x0ebf994a /* generate_pos_table */, 0x382c6686 /* wor_hud_generate_pos_table */, 0xefb9c9f6 /* _orig */,
		  "band: generate_pos_table wrapped (3-highway border lean follows the narrowed highways)" },
		// 1.41: WoR's 6th star at 100% notes in quickplay (build.py SIXTH_STAR_SCRIPT wraps the DE's star rating)
		{ 0xdbc9b21e /* star rating (guitar_progression) */, 0x128fac03 /* wor_hud_star_rating */, 0x3b1ad767 /* _orig */,
		  "6th star: star rating wrapped (6 stars at 100% notes in quickplay)" },
		// 1.43: band star sparks = the 1-player ones with this theme (d1be6858's textures aren't in our pak)
		{ 0xd1be6858 /* multiplayer star sparks */, 0x7643f53b /* wor_hud_star_sparks_mp */, 0x856aa58f /* _orig */,
		  "band star: multiplayer star sparks wrapped (the 1-player sparks with the WoR theme)" },
		// 1.87 (user 2026-10-31: star meter animation): WoR's star-earned burst instead of the DE's 4 note-hit explosions
		// (tools/wor_star_burst.py; the band's sparks above end up here too)
		{ 0x815d0bdf /* Star_Meter_Sparks01 */, 0xce1c7b67 /* wor_hud_star_burst */, 0x3ef30b70 /* _orig */,
		  "star earned: Star_Meter_Sparks01 wrapped (WoR's burst with the WoR theme)" },
		// 1.88 (2026-11-03): the DE's phrase end (vocals_highway_fx ddb4a0e3: quality 0..1, player) also runs WoR's grade
		// flip in the vocalist's panel and fills its phrase box (tools/wor_vocals.py grade_scripts)
		{ 0xddb4a0e3 /* vocal phrase end */, 0x041477f9 /* wor_hud_vocal_phrase_end */, 0x251543c5 /* _orig */,
		  "vocals: phrase end wrapped (WoR's grade flip and phrase box with the WoR theme)" },
		// 1.89 (user 2026-11-04: "an orange trail behind the green plasma line"): the pitch trace (ekgelement, Waveform_UI)
		// gets WoR's colours with the WoR theme: yellow on the sung parts, cyan in star power (tools/wor_vocals.py
		// paint_scripts)
		{ 0x3904fa2f /* vocals_setup_paint_material */, 0xb9df17cf /* wor_hud_vocal_paint_setup */, 0xfcc350b4 /* _orig */,
		  "vocals: pitch trace setup wrapped (WoR's yellow with the WoR theme)" },
		{ 0x3624a295 /* vocals_paint_star_power_on */, 0xa022dedb /* wor_hud_vocal_paint_sp_on */, 0x44fa89e1 /* _orig */,
		  "vocals: pitch trace star power on wrapped (WoR's cyan)" },
		{ 0xec5b0d0c /* vocals_paint_star_power_off */, 0x7da967e7 /* wor_hud_vocal_paint_sp_off */, 0x99a79245 /* _orig */,
		  "vocals: pitch trace star power off wrapped (WoR's yellow)" },
		// 1.89 (user 2026-11-06: no line behind the now line, the sung parts of the notes filled): with the WoR theme the
		// DE's sprite paint (vocal_enable_material_paint 0); its segments are WoR's solid note fills
		{ 0xc17842d5 /* vocals_create_paint */, 0xa7dae24f /* wor_hud_vocal_create_paint */, 0x2e17fb87 /* _orig */,
		  "vocals: sung-note paint wrapped (WoR's filled notes with the WoR theme)" },
#ifdef WOR_DEV
		// test harness (build.py --dev TEST_SCRIPTS): with [WoR_HUD] TestAutoLaunch=1 the title screen runs the DE's
		// AutoLaunch setup (tests/capture_band.py); stock title screen otherwise
		{ 0x7ebab753 /* ui_create_boot_iis */, 0x4829489f /* wor_hud_ui_create_boot_iis */, 0xeb505f15 /* _orig */,
		  "test harness: ui_create_boot_iis wrapped ([WoR_HUD] TestAutoLaunch=1 boots into [AutoLaunch])" },
#endif
		// 1.41: battle pieces fade in like the other modes' hud_root (tools/wor_battle.py)
		{ 0x3ff49f85 /* setup_hud */, 0x7cd1f1ed /* wor_hud_setup_hud */, 0x08c53c35 /* _orig */,
		  "battle: setup_hud wrapped (battle pieces start hidden)" },
		{ 0x3e6a9eb0 /* move_2d_elements_to_default */, 0x4ad1e01b /* wor_hud_move_2d_elements_to_default */, 0xae083847 /* _orig */,
		  "battle: move_2d_elements_to_default wrapped (battle pieces fade in with the intro)" },
		// 1.35: no messages above the highway in any mode with the WoR theme (tools/wor_modes.py)
		{ 0x8a3b4c01 /* hud_create_message */, 0xbca8b3cd /* wor_hud_hud_create_message */, 0x68c30716 /* _orig */,
		  "messages: hud_create_message wrapped (none above the highway with the WoR theme)" },
		// 1.86 (user 2026-10-30): none on the vocal highway either (star power ready, phrase grades)
		{ 0x7ede9325 /* vocals_message */, 0xe9b7b754 /* WoR_HUD_vocals_message */, 0xeb01987c /* _orig */,
		  "messages: vocals_message wrapped (none on the vocal highway with the WoR theme)" },
		{ 0xa076e10c /* HUD_attach_widget_band_faceoff_meter */, 0xcd9c2a12 /* wrapper */, 0xb668444b /* _orig */,
		  "versus: HUD_attach_widget_band_faceoff_meter wrapped (WoR versus meter shown when attached)" },
		// 1.40: band score group (tools/wor_band.py): WoR's band multiplier bulb on our score group
		{ 0x8d93464f /* HUD_attach_widget_band_meter */, 0xcce38751 /* wor_hud_hud_attach_widget_band_meter */, 0x508cb926 /* _orig */,
		  "band: HUD_attach_widget_band_meter wrapped (WoR band multiplier bulb)" },
		// 1.40: per-player star power with this theme: six segments of the 1-player tube copy, the band's star power in
		// band / co-op (tools/wor_mp.py); other themes keep the DE's three segments inside the same script
		{ 0x648b078c /* HUD_attach_widget_player_star_power */, 0x53a4f299 /* wor_hud_hud_attach_widget_player_star_power */, 0,
		  "star power: HUD_attach_widget_player_star_power replaced (1-player tube on every player)" },
		{ 0xd267c276 /* HUD_attach_widget_player_health */, 0x463bdb7e /* wrapper */, 0xd030a5a0 /* _orig */,
		  "multiplayer: HUD_attach_widget_player_health wrapped (per-player rock tube shown when attached)" },
		// 1.25: WoR loading screen (its load wheel spins) and WoR helper pills (screens can't force their colours)
		{ 0x74d55bee /* create_loading_screen */, 0x16420b70 /* wor_hud_create_loading_screen */, 0xa8cfacd3 /* _orig */,
		  "loading screen: create_loading_screen wrapped (WoR load wheel spins)" },
		{ 0xa3428532 /* set_user_control_color */, 0xb497ac21 /* wor_hud_set_user_control_color */, 0x6a7342a4 /* _orig */,
		  "helper pills: set_user_control_color wrapped (WoR pill colours on every screen)" },
		// 1.27: the gamertag pill ("Controller 2") gets the WoR pill colours too (the DE hardcodes green)
		{ 0xf4d9a825 /* add_user_control_helper */, 0x70703cd2 /* wor_hud_add_user_control_helper */, 0xdb9c5de2 /* _orig */,
		  "helper pills: add_user_control_helper wrapped (gamertag pill in the WoR pill colours)" },
		// 1.26: WoR popup boxes and pause menu (tools/wor_menus.py)
		{ 0xae7ee7a3 /* create_popup_warning_menu */, 0x02e1432d /* wrapper */, 0xc37ce317 /* _orig */,
		  "popup: WoR descs while the WoR popup theme is on" },
		{ 0xe8f07af7 /* create_popup_warning_text */, 0x446fde79 /* wrapper */, 0x0c4d6d6c /* _orig */,
		  "popup: WoR title colour" },
		{ 0xa88dea1c /* create_popup_warning_menu_option */, 0xa6c23e37 /* wrapper */, 0x80199521 /* _orig */,
		  "popup: WoR option font, colour and brush bar" },
		{ 0x830bd68d /* menu_popup_focus */, 0x892ced82 /* wrapper */, 0xddbfc1f5 /* _orig */,
		  "popup: WoR focus" },
		{ 0x0cd171d4 /* menu_popup_unfocus */, 0x3a428e18 /* wrapper */, 0xe23bbdf8 /* _orig */,
		  "popup: WoR unfocus" },
		{ 0x09e116bf /* ui_create_pausemenu */, 0x9b050bdb /* wrapper */, 0x54c07f17 /* _orig */,
		  "pause: WoR desc, song info and item style" },
		{ 0x96351a14 /* menu_item_focus */, 0xb1a0329a /* wrapper */, 0x0ca8ea66 /* _orig */,
		  "pause: WoR item focus" },
		{ 0x3e80db22 /* menu_item_unfocus */, 0xae35e188 /* wrapper */, 0x14eb4c76 /* _orig */,
		  "pause: WoR item unfocus" },
		{ 0x5a1e070c /* GuitarEvent_StarSequenceBonus */, 0xed70cd19 /* wor_hud_star_sequence_bonus */, 0xbf6c01bd /* _orig */,
		  "star power awarded: Band Hero's sound (= WoR's) by default with the WoR theme" },
		{ 0x513316d1 /* Create_HandsOfGod */, 0xc1862c7b /* wor_hud_create_handsofgod */, 0xba256701 /* _orig */,
		  "you rock: WoR's exploding text, lightning and explosion with the WoR You Rock theme" },
		// 1.58: the DE's per-theme vocal setup (note textures, lyric font) also sets the DE's vocal globals for this theme
		// (lyric size / colours, note colours, comet sparks: tools/wor_vocals.py WoR_HUD_vocals_globals)
		{ 0x74586fa3 /* vocal note setup by HUD theme */, 0xc562eff5 /* wor_hud_vocal_note_setup */, 0x1a8c9562 /* _orig */,
		  "vocals: per-theme note setup wrapped (WoR lyrics, notes and comet with the WoR theme)" },
		// 1.61: practice from a band song crashed (anim pak flushed while the band held it): build.py PRACTICE_GUARD_SCRIPT
		{ 0x0a8529c3 /* guitar_force_unload_anim_paks */, 0x7000ff0c /* wor_hud_force_unload_anim_paks */, 0,
		  "practice crash guard: guitar_force_unload_anim_paks skips anim paks the band still holds" },
		// 1.99: pause -> Practice crashed (gem paks unloaded under the paused song's live HUD): build.py WoR_HUD_Load_Venue
		{ 0x9da7a3e3 /* Load_Venue */, 0xde8d6fe7 /* wor_hud_load_venue */, 0xe67dbbbc /* _orig */,
		  "practice crash guard 2: Load_Venue kills the gem scroller first when the HUD is still up (pause -> practice)" },
		// 2.23: pause -> Practice in quickplay only restarted the song (the DE's GHWT pause menu skips the practice
		// warning): qb/practice_guard.q WoR_HUD_add_menu_item points that one item at UIState_practice_warning
		{ 0x91f51450 /* add_menu_item */, 0x2a08ed5b /* wor_hud_add_menu_item */, 0xe334ddcb /* _orig */,
		  "practice guard 3: the pause menu's Practice goes through the practice warning (quickplay / career)" },
		// 2.13 (user 2026-11-30): WoR's karaoke vocal view (tools/wor_karaoke.py): the static view's phrase lyrics as two
		// big lines with the strip hidden; Karaoke in band mode's vocal view menu and the pause menu's view toggle.
		// (vocals_create_phrase_lyrics is not wrapped: dead QB, the engine builds those lyrics natively; a QB watcher
		// mirrors them, WoR_HUD_karaoke_watch)
		{ 0xb6978733 /* options_change_vocals_highway_view */, 0x415962d8 /* wrapper */, 0x4b3f470f /* _orig */,
		  "karaoke: options_change_vocals_highway_view wrapped (Scrolling -> Static -> Karaoke)" },
		{ 0x73992ac3 /* ui_band_mode_create_menu_lefty */, 0x4bbba64a /* wrapper */, 0x495fa66a /* _orig */,
		  "karaoke: ui_band_mode_create_menu_lefty wrapped (Karaoke in band mode's vocal view menu)" },
		{ 0xbbba6a37 /* ui_band_mode_choose */, 0x295e7753 /* wrapper */, 0x42a5960b /* _orig */,
		  "karaoke: ui_band_mode_choose wrapped (the karaoke flag set with the vocal view)" },
		{ 0xaa167043 /* ui_create_options_vocals_view_warning */, 0x5074a7eb /* replacement */, 0,
		  "karaoke: ui_create_options_vocals_view_warning replaced (the popup names Karaoke)" },
	};

	uint8_t *find_symbol(uint32_t checksum)
	{
		uint8_t **buckets = *reinterpret_cast<uint8_t ***>(kSymbolTable);
		if (!buckets)
			return nullptr;
		for (uint8_t *e = buckets[checksum & 0x7fff]; e; e = *reinterpret_cast<uint8_t **>(e + 0x10))
			if (*reinterpret_cast<uint32_t *>(e + 4) == checksum)
				return e;
		return nullptr;
	}

	// a symbol's type and value: flags + type (+0..3), +8 and the script data (+0xc); +4 checksum, +0x10 next stay
	void copy_symbol(uint8_t *dst, const uint8_t *src)
	{
		memcpy(dst, src, 4);
		memcpy(dst + 8, src + 8, 8);
	}

	void script_swaps_try()
	{
		if (!find_symbol(kScriptSwaps[0].with))
			return;                                       // the mod's QB isn't loaded yet
		g_script_swaps_done = true;
		for (const ScriptSwap &s : kScriptSwaps)
		{
			uint8_t *dst = find_symbol(s.target), *src = find_symbol(s.with), *save = s.save_to ? find_symbol(s.save_to) : nullptr;
			if (!dst || !src || (s.save_to && !save) || dst[2] != 7 || src[2] != 7 || (save && save[2] != 7))
			{
				log("script swap %08x <- %08x skipped (missing or unexpected symbols)", s.target, s.with);
				continue;
			}
			if (save)
				copy_symbol(save, dst);
			copy_symbol(dst, src);
			log("%s", s.what);
		}
	}
