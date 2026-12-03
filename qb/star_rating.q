// WoR_HUD_star_rating: WoR's 6th star at 100% notes in quickplay.
// QB source in the GH SDK's text form, read by build.py qb_source('star_rating'): lines starting with // are
// notes and are stripped before compiling; {{NAME}} is filled by the build.
Script WoR_HUD_star_rating [
	:i $WoR_HUD_star_rating_orig$ isNull
	:i $stars$ = %GLOBAL%$[a59e86b4]$
	:i $progress$ = %GLOBAL%$[fcd2f8a1]$
	:i if (%GLOBAL%$stars$ = %i(5))
		:i if $[4c1beb8d]$$value$ = $WoR_HUD_sixth_star$
			:i $gamemode_gettype$
// 2026-10-30 band run (all bots, 5 stars to the end): one line the first time 5 stars show
			:i if (~$WoR_HUD_6th_seen$ = %i(0))
				:i $change$$WoR_HUD_6th_seen$ = %i(1)
				:i $printf$%s("WoR_HUD: 6th star check: type %t, no-miss flag %f")$t$ = %GLOBAL%$type$$f$ = (~$[454d9e8b]$)
			:i endif
			:i if (%GLOBAL%$type$ = $quickplay$)
				:i if (~$[454d9e8b]$ = %i(1))
					:i $GameMode_GetNumPlayersShown$
					:i $all_hit$ = %i(1)
					:i $any_done$ = %i(0)
					:i $player$ = %i(1)
					:i while 
// 2026-10-30: a vocalist's note counts aren't instrument notes; the no-miss flag covers them
						:i if NOT $playerinfoequals$%GLOBAL%$player$$part$ = $Vocals$
							:i $getplayerinfo$%GLOBAL%$player$$notes_hit$
							:i $getplayerinfo$%GLOBAL%$player$$total_notes$
							:i $getplayerinfo$%GLOBAL%$player$$max_notes$
							:i if (%GLOBAL%$notes_hit$ < %i(1))
								:i $all_hit$ = %i(0)
							:i endif
							:i if NOT (%GLOBAL%$notes_hit$ = %GLOBAL%$total_notes$)
								:i $all_hit$ = %i(0)
							:i endif
							:i if NOT (%GLOBAL%$notes_hit$ = %GLOBAL%$max_notes$)
								:i $all_hit$ = %i(0)
							:i else 
								:i $any_done$ = %i(1)
							:i endif
						:i endif
						:i %GLOBAL%$player$ = (%GLOBAL%$player$ + %i(1))
					:i loop_to %GLOBAL%$num_players_shown$
// some player is through the chart but the check still fails: say why, a few times
					:i if (%GLOBAL%$all_hit$ = %i(0))
						:i if (%GLOBAL%$any_done$ = %i(1))
							:i if (~$WoR_HUD_6th_dbg$ < %i(3))
								:i $change$$WoR_HUD_6th_dbg$ = (~$WoR_HUD_6th_dbg$ + %i(1))
								:i $player$ = %i(1)
								:i while 
									:i $getplayerinfo$%GLOBAL%$player$$notes_hit$
									:i $getplayerinfo$%GLOBAL%$player$$total_notes$
									:i $getplayerinfo$%GLOBAL%$player$$max_notes$
									:i $printf$%s("WoR_HUD: 6th star player %p: hit %h, total %t, max %m")$p$ = %GLOBAL%$player$$h$ = %GLOBAL%$notes_hit$$t$ = %GLOBAL%$total_notes$$m$ = %GLOBAL%$max_notes$
									:i %GLOBAL%$player$ = (%GLOBAL%$player$ + %i(1))
								:i loop_to %GLOBAL%$num_players_shown$
							:i endif
						:i endif
					:i endif
					:i if (%GLOBAL%$all_hit$ = %i(1))
						:i $stars$ = %i(6)
						:i $progress$ = %f(1.0)
					:i endif
				:i endif
			:i endif
		:i endif
	:i endif
	:i return$[a59e86b4]$ = %GLOBAL%$stars$$[fcd2f8a1]$ = %GLOBAL%$progress$
	:i endfunction
]

// placeholder: the plugin moves the DE script's data here
Script WoR_HUD_star_rating_orig [
	:i $printf$%s("WoR_HUD: star rating placeholder ran, plugin swap missing")
	:i return$[a59e86b4]$ = %i(0)$[fcd2f8a1]$ = %f(0.0)
	:i endfunction
]

SectionInteger WoR_HUD_6th_seen 0

SectionInteger WoR_HUD_6th_dbg 0
