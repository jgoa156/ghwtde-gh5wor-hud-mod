// the practice crash guards (every theme).
// QB source in the GH SDK's text form, read by build.py qb_source('practice_guard'): lines starting with // are
// notes and are stripped before compiling; {{NAME}} is filled by the build.
Script WoR_HUD_force_unload_anim_paks [
	:i $WoR_HUD_flush_free_paks$$checksum$ = $Anim_Loop_DRUM_Pakman_Links$
	:i $WoR_HUD_flush_free_paks$$checksum$ = $Anim_Loop_GUIT_SINGER_Pakman_Links$
	:i if NOT $GotParam$$not_wli$
		:i $WoR_HUD_flush_free_paks$$checksum$ = $Anim_Intro_Win_Pakman_Links$
		:i $WoR_HUD_flush_free_paks$$checksum$ = $Anim_Lose_Pakman_Links$
		:i $WoR_HUD_flush_free_paks$$checksum$ = $Anim_StarPower_Pakman_Links$
	:i endif
	:i endfunction
]

// the DE's mpm_flush_all_paks_eachlink, with mpm_has_no_handles checked before each flush
Script WoR_HUD_flush_free_paks [
	:i $maps_array$ = ((~$mpm_state$)->%GLOBAL%$checksum$->$maps$)
	:i $i$ = %i(0)
	:i $GetArraySize$%GLOBAL%$maps_array$
	:i if (%GLOBAL%$array_size$ > %i(0))
		:i while 
			:i $entry$ = (%GLOBAL%$maps_array$:a{%GLOBAL%$i$:a})
			:i if NOT ((%GLOBAL%$entry$->$pak$) = $None$)
				:i if $mpm_has_no_handles$$map_entry$ = %GLOBAL%$entry$
					:i $mpm_flush_pak$$pak$ = (%GLOBAL%$entry$->$pak$)$links$ = %GLOBAL%$checksum$$async$ = %i(0)
				:i else 
					:i $printf$%s("WoR_HUD: anim pak %p still held, not flushed, practice crash guard")$p$ = (%GLOBAL%$entry$->$pak$)
				:i endif
			:i endif
			:i $i$ = (%GLOBAL%$i$ + %i(1))
		:i loop_to %GLOBAL%$array_size$
	:i endif
	:i endfunction
]

// Practice crash 2 (user 2026-11-09: "it happens solely when switching from normal quickplay directly to
// practice"; Logs\debug.txt + WER dump in tests/results/practice-crash-20261109): pause menu -> Practice never runs
// kill_gem_scroller (the song-end path does, WoR's gameplay exit does too), so the paused song's HUD is still up
// when start_song's Load_Venue runs gemthemes_unload_paks. Our border / SP / You Rock textures ride in the gem paks
// (build_border_gempak), so the next frame drew a live 2D sprite on a freed texture: access violation in
// d3d9.dll (null + 8) under the 2D sprite draw. start_song kills the scroller right AFTER Load_Venue anyway; with
// the HUD still up this does it right before (plugin 1.99 swaps Load_Venue). Every theme: a crash guard.
Script WoR_HUD_Load_Venue [
	:i if $ScreenElementExists$$id$ = $hud_root$
		:i $printf$%s("WoR_HUD: HUD still up at Load_Venue, killing the gem scroller first, practice crash guard 2")
		:i $kill_gem_scroller$
	:i endif
	:i $WoR_HUD_Load_Venue_orig$ isNull
	:i endfunction
]

// the swap saves the DE's Load_Venue here; it must exist as a script or the plugin skips the swap (1.99 first build)
Script WoR_HUD_Load_Venue_orig [
	:i $printf$%s("WoR_HUD: Load_Venue placeholder ran, plugin swap missing")
	:i endfunction
]

// Practice 3 (user 2026-12-03: pause -> Practice from a quickplay song "solely resets" the song; from the failed
// menu or the main menu practice works): the DE's GHWT-style pause menu (the else branch of ui_create_pausemenu,
// used by the default and the WoR pause themes) gives quickplay's Practice item choose_state =
// uistate_practice_select_speed, so the speed select's play_song restarts the song still in p1_quickplay. The failed
// menu and the DE's ghshits pause theme send it to UIState_practice_warning instead, which kills the song and opens
// the section select in practice. This does the same for every pause theme (plugin 2.23 swaps add_menu_item); in
// practice itself (game_mode training) the speed select is the right target and stays.
Script WoR_HUD_add_menu_item [
	:i if $GotParam$$choose_state$
		:i if (%GLOBAL%$choose_state$ = $uistate_practice_select_speed$)
			:i if NOT (~$game_mode$ = $training$)
				:i $printf$%s("WoR_HUD: pause menu Practice item sent to the practice warning, practice guard 3")
				:i $choose_state$ = $UIState_practice_warning$
			:i endif
		:i endif
	:i endif
	:i $WoR_HUD_add_menu_item_orig$ isNull
	:i if $GotParam$$item_container_id$
		:i return$item_container_id$ = %GLOBAL%$item_container_id$
	:i endif
	:i endfunction
]

// the swap saves the DE's add_menu_item here (it must exist as a script)
Script WoR_HUD_add_menu_item_orig [
	:i $printf$%s("WoR_HUD: add_menu_item placeholder ran, plugin swap missing")
	:i endfunction
]
