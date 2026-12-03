// WoR_HUD_star_sparks_mp: the star burst on multiplayer score boxes.
// QB source in the GH SDK's text form, read by build.py qb_source('star_sparks_mp'): lines starting with // are
// notes and are stripped before compiling; {{NAME}} is filled by the build.
Script WoR_HUD_star_sparks_mp [
	:i if $[4c1beb8d]$$value$ = $WoR_HUD_sixth_star$
		:i $Star_Meter_Sparks01$ isNull
	:i else 
		:i $WoR_HUD_star_sparks_mp_orig$ isNull
	:i endif
	:i endfunction
]

Script WoR_HUD_star_sparks_mp_orig [
	:i $printf$%s("WoR_HUD: band star sparks placeholder ran, plugin swap missing")
	:i endfunction
]
