// the test harness (build.py --dev only): boot into [AutoLaunch], bot star power, SP states, karaoke.
// QB source in the GH SDK's text form, read by build.py qb_source('test_harness'): lines starting with // are
// notes and are stripped before compiling; {{NAME}} is filled by the build.
Script WoR_HUD_ui_create_boot_iis [
// 2026-10-29 (user: "background still black"): the venue loaded, but the boot screen's intro
// camera (ui_boot_iis_camera, started before the jump into the song) stayed on. With the test
// key the boot screen is skipped entirely, like the DE's own developer AutoLaunch from startup
	:i $[e5eb89ff]$$section$ = %s("WoR_HUD")$key$ = %s("TestAutoLaunch")$default$ = %i(0)
	:i if (%GLOBAL%$value$ = %i(1))
		:i $SpawnScriptLater$$WoR_HUD_test_autolaunch$
		:i return
	:i endif
	:i $WoR_HUD_ui_create_boot_iis_orig$ isNull
	:i endfunction
]

Script WoR_HUD_ui_create_boot_iis_orig [
	:i $printf$%s("WoR_HUD: boot screen placeholder ran, plugin swap missing")
	:i endfunction
]

Script WoR_HUD_test_autolaunch [
	:i $wait$%f(1.0)$seconds$
	:i $[40f2dacd]$$section$ = %s("AutoLaunch")$key$ = %s("Venue")$default$ = %s("z_norway")
	:i $printf$%s("WoR_HUD: test autolaunch into %g")$g$ = %GLOBAL%$[3684fc56]$
	:i $change$$primary_controller_assigned$ = %i(1)
// the title screen's intro camera (menu_transitions task_menu_default_anim_in: PlayIGCCam
// menu_view_cam) kept running into the song: black venue behind the HUD (2026-10-29)
	:i $KillCamAnim$$name$ = $menu_view_cam$
	:i $[581325cc]$$venue_string$ = %GLOBAL%$[3684fc56]$
	:i endfunction
]

// Bot star power (user 2026-10-26: "fix tests to actually use star power, at the same time
// when in bands"): the DE's bots never deploy it (player_status bot_star_power stays 0). With
// TestAutoLaunch=1, every song's setup_hud (our wrapper) starts one watcher that deploys star
// power for every player at once through the DE's own star_power_activate_and_drain (what the
// band tutorial and vocals_activate_starpower spawn): when all are ready (band scoring: the
// band pool holds a deployment for each), or after 20 s for the ones that are. Not in battle
// (its star power is the attacks).
Script WoR_HUD_test_sp_start [
	:i $[e5eb89ff]$$section$ = %s("WoR_HUD")$key$ = %s("TestAutoLaunch")$default$ = %i(0)
	:i if (%GLOBAL%$value$ = %i(1))
		:i $KillCamAnim$$name$ = $menu_view_cam$
// the title screen's camera, again in the song
// 2026-12-02 (v1 release gate, user: "its CRUCIAL that we test with background on"): the boot
// screen's destroy script (ui_destroy_boot_iis) puts the DE's screenfader up (fadetoblack on,
// alpha 1, z -100: over the venue, under the HUD); the menus take it down on the normal path,
// nothing did on ours, so every bot run drew the venue black. Test runs only
		:i if $ScreenElementExists$$id$ = $screenfader$
			:i $printf$%s("WoR_HUD: test: the boot screen fader was still up at the song start, taken down")
		:i else
			:i $printf$%s("WoR_HUD: test: no screen fader at the song start")
		:i endif
		:i $fadetoblack$$Off$$time$ = %f(0.0)$no_wait$
		:i $KillSpawnedScript$$id$ = $WoR_HUD_test_sp$
		:i $[e5eb89ff]$$section$ = %s("WoR_HUD")$key$ = %s("TestKaraoke")$default$ = %i(0)
		:i if (%GLOBAL%$value$ = %i(1))
			:i $spawnscriptnow$$WoR_HUD_test_karaoke$
		:i endif
		:i $[e5eb89ff]$$section$ = %s("WoR_HUD")$key$ = %s("TestSPStates")$default$ = %i(0)
		:i if (%GLOBAL%$value$ = %i(1))
			:i $spawnscriptnow$$WoR_HUD_test_sp_states$$id$ = $WoR_HUD_test_sp$
		:i else
			:i $spawnscriptnow$$WoR_HUD_test_sp$$id$ = $WoR_HUD_test_sp$
		:i endif
	:i endif
	:i endfunction
]

// 2026-10-28 (comparison against WoR footage): [WoR_HUD] TestSPStates=1 replaces the bot watcher
// with fixed star power states, so every capture shows the same ones: 25, 45 (charging), 70,
// 100 (ready) for 4 s each, then deploy and drain (the DE's star_power_activate_and_drain, like
// the band tutorial), repeated. The amounts go to every player and the band pool.
Script WoR_HUD_test_sp_set [
	:i $GameMode_GetNumPlayersShown$
	:i $p$ = %i(1)
	:i while 
		:i $getplayerinfo$%GLOBAL%$p$$checksum$
		:i $change$$structurename$ = %GLOBAL%$checksum$$star_power_amount$ = %GLOBAL%$level$
		:i $change$$structurename$ = %GLOBAL%$checksum$$star_power_display_amount$ = %GLOBAL%$level$
		:i %GLOBAL%$p$ = (%GLOBAL%$p$ + %i(1))
	:i loop_to %GLOBAL%$num_players_shown$
	:i $change$$structurename$ = $band1_status$$star_power_amount$ = %GLOBAL%$level$
	:i $change$$structurename$ = $band1_status$$star_power_display_amount$ = %GLOBAL%$level$
	:i $printf$%s("WoR_HUD: test star power level %l")$l$ = %GLOBAL%$level$
	:i endfunction
]

// 2.13 (user 2026-11-30: karaoke mode, tools/wor_karaoke.py): with [WoR_HUD] TestKaraoke=1
// (set and reverted by tests/capture_band.py --karaoke) the karaoke flag is on (the test's
// flag wins over the save) and the first song start sets every player's view to static and
// restarts the song, as the pause menu's view toggle does (options_change_vocals_highway_view:
// set the view, stop sounds, career_restart_song); the restarted song finds the view static
// and goes on. The save is restored by the harness.
Script WoR_HUD_test_karaoke [
	:i $change$$WoR_HUD_karaoke_test$ = %i(1)
	:i $change$$WoR_HUD_karaoke$ = %i(1)
	:i $wait$%f(1.0)$seconds$
	:i $GameMode_GetNumPlayersShown$
	:i $restart$ = %i(0)
	:i $p$ = %i(1)
	:i while 
		:i if NOT $playerinfoequals$%GLOBAL%$p$$vocals_highway_view$ = $static$
			:i $SetPlayerInfo$%GLOBAL%$p$$vocals_highway_view$ = $static$
			:i %GLOBAL%$restart$ = %i(1)
		:i endif
		:i %GLOBAL%$p$ = (%GLOBAL%$p$ + %i(1))
	:i loop_to %GLOBAL%$num_players_shown$
	:i if (%GLOBAL%$restart$ = %i(1))
		:i $printf$%s("WoR_HUD: test karaoke: view set, restarting the song")
		:i $GH3_SFX_fail_song_stop_sounds$
		:i $spawnscriptnow$$career_restart_song$
	:i else
		:i $printf$%s("WoR_HUD: test karaoke: view is static")
	:i endif
	:i endfunction
]

Script WoR_HUD_test_sp_states [
	:i if (~$game_mode$ = $p2_battle$)
		:i return
	:i endif
	:i $wait$%f(12.0)$seconds$
// past the song's title card (2026-10-28 run)
	:i while 
// 2026-10-29: the loop outlived the song (a 1v run deployed star power while the HUD was
// unloading, then crashed in the game's code): stop with the gameplay HUD
{{TEST_SP_STOP}}		:i $WoR_HUD_test_sp_set$$level$ = %f(25.0)
		:i $wait$%f(4.0)$seconds$
		:i $WoR_HUD_test_sp_set$$level$ = %f(45.0)
		:i $wait$%f(4.0)$seconds$
		:i $WoR_HUD_test_sp_set$$level$ = %f(70.0)
		:i $wait$%f(4.0)$seconds$
		:i $WoR_HUD_test_sp_set$$level$ = %f(85.0)
		:i $wait$%f(4.0)$seconds$
{{TEST_SP_STOP}}		:i $GameMode_GetNumPlayersShown$
		:i $p$ = %i(1)
		:i while 
			:i $getplayerinfo$%GLOBAL%$p$$checksum$
			:i $getplayerinfo$%GLOBAL%$p$$player$
			:i $getplayerinfo$%GLOBAL%$p$$text$
			:i $spawnscriptnow$$star_power_activate_and_drain$$params$ = :s{$player_status$ = %GLOBAL%$checksum$$player$ = %GLOBAL%$player$$player_text$ = %GLOBAL%$text$:s}
			:i %GLOBAL%$p$ = (%GLOBAL%$p$ + %i(1))
		:i loop_to %GLOBAL%$num_players_shown$
		:i $printf$%s("WoR_HUD: test star power deployed")
		:i $wait$%f(12.0)$seconds$
	:i loop_to %i(100)
	:i endfunction
]

Script WoR_HUD_test_sp [
	:i if (~$game_mode$ = $p2_battle$)
		:i return
	:i endif
	:i $printf$%s("WoR_HUD: test star power watcher on")
	:i $waited$ = %i(0)
	:i $hud_seen$ = %i(0)
	:i while 
		:i $wait$%f(0.25)$seconds$
		:i if $ScreenElementExists$$id$ = $hud_root$
			:i %GLOBAL%$hud_seen$ = %i(1)
		:i elseif (%GLOBAL%$hud_seen$ = %i(1))
			:i $printf$%s("WoR_HUD: test star power stopped, song over")
			:i return
		:i endif
		:i $GameMode_GetNumPlayersShown$
		:i $ready$ = %i(0)
		:i $active$ = %i(0)
		:i $p$ = %i(1)
		:i while 
			:i $getplayerinfo$%GLOBAL%$p$$checksum$
			:i if (~%GLOBAL%$checksum$->$star_power_used$ = %i(1))
				:i %GLOBAL%$active$ = (%GLOBAL%$active$ + %i(1))
			:i elseif (~%GLOBAL%$checksum$->$star_power_amount$ >= %i(50))
				:i %GLOBAL%$ready$ = (%GLOBAL%$ready$ + %i(1))
			:i endif
			:i %GLOBAL%$p$ = (%GLOBAL%$p$ + %i(1))
		:i loop_to %GLOBAL%$num_players_shown$
		:i $go$ = %i(0)
		:i if (%GLOBAL%$active$ = %i(0))
			:i if (%GLOBAL%$ready$ = %GLOBAL%$num_players_shown$)
				:i $go$ = %i(1)
			:i endif
			:i if ($GameMode_IsBandScoring$)
				:i if (~$band1_status$->$star_power_amount$ >= (%GLOBAL%$num_players_shown$ * (%f(100.0) / %f(6.0))))
					:i $go$ = %i(1)
				:i endif
			:i endif
			:i if (%GLOBAL%$ready$ > %i(0))
				:i %GLOBAL%$waited$ = (%GLOBAL%$waited$ + %i(1))
				:i if (%GLOBAL%$waited$ >= %i(80))
					:i $go$ = %i(1)
				:i endif
			:i endif
		:i endif
		:i if (%GLOBAL%$go$ = %i(1))
			:i $printf$%s("WoR_HUD: test star power, %r of %n players ready")$r$ = %GLOBAL%$ready$$n$ = %GLOBAL%$num_players_shown$
			:i $p$ = %i(1)
			:i while 
				:i $getplayerinfo$%GLOBAL%$p$$checksum$
				:i $getplayerinfo$%GLOBAL%$p$$player$
				:i $getplayerinfo$%GLOBAL%$p$$text$
				:i $fire$ = %i(0)
				:i if (~%GLOBAL%$checksum$->$star_power_amount$ >= %i(50))
					:i $fire$ = %i(1)
				:i endif
				:i if ($GameMode_IsBandScoring$)
					:i $fire$ = %i(1)
				:i endif
				:i if (%GLOBAL%$fire$ = %i(1))
					:i $spawnscriptnow$$star_power_activate_and_drain$$params$ = :s{$player_status$ = %GLOBAL%$checksum$$player$ = %GLOBAL%$player$$player_text$ = %GLOBAL%$text$:s}
				:i endif
				:i %GLOBAL%$p$ = (%GLOBAL%$p$ + %i(1))
			:i loop_to %GLOBAL%$num_players_shown$
			:i $waited$ = %i(0)
			:i $wait$%f(2.0)$seconds$
		:i endif
	:i loop_to 
	:i endfunction
]
