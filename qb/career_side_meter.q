// WoR_HUD_career_side_meter: no rock tube in career face-off (boss battles).
// QB source in the GH SDK's text form, read by build.py qb_source('career_side_meter'): lines starting with // are
// notes and are stripped before compiling; {{NAME}} is filled by the build.
Script WoR_HUD_career_side_meter [
	:i if (~$game_mode$ = $p2_faceoff$ OR ~$game_mode$ = $p2_pro_faceoff$ OR ~$game_mode$ = $p2_battle$)
		:i return$true$
	:i endif
// career face-off = a boss battle in p1_career: no rock tube, only the versus meter (user 2026-10-22)
	:i if (~$boss_battle$ = %i(1))
		:i return$true$
	:i endif
	:i if (~$game_mode$ = $p1_career$)
		:i if $[4c1beb8d]$$value$ = $WoR_HUD_career_meter$
			:i return$false$
		:i endif
		:i return$true$
	:i endif
	:i return$false$
	:i endfunction
]
