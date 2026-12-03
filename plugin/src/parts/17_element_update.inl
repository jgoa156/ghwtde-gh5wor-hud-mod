// the per-element update hook (dispatch to every feature).
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	void __fastcall element_update_hook(void *element, void *edx)
	{
		if (element)
		{
			needle_remap(element);
			if (fabsf(f32(element, kElementZ) - kMpSrcZ) < 1e-4f)
				mp_tube_source(element);
			else if (fabsf(f32(element, kElementZ) - kVPpFillZ) < 1e-5f)
				vocal_pp_fill(element);
			vs_streak_size(element);
			// (1.92/1.93's z-matched streak alpha is gone: the DE's widget re-showed it; the streak's container is now driven by a
			// conditional widget on the DE's own streak value, wor_band.py WoR_HUD_HUD_attach_widget_band_meter)
			vocal_edge_fade(element);
			const uint32_t tex = texture_of(element);
			// 1.93 (user 2026-11-07: "vocals must NOT show the vocal icon"; band run 045835: the microphone in the vocal
			// panel's "xN" box at x1): that box (z 0.2, unique, at its desc size) gets the vocal x1 image instead
			if (tex == kHighwayIcons[3] && fabsf(f32(element, kElementZ) - kVNixieZ) < 1e-4f &&
			    fabsf(f32(element, kElementDims) - kVNixieW) < 0.01f && fabsf(f32(element, kElementDims + 4) - kVNixieH) < 0.01f)
			{
				set_texture(element, kVMultTex[0]);
				static int mic_logs = 0;
				if (mic_logs++ < 3)
					log("multiplier: the vocal panel's microphone replaced by its x1");
			}
			if (tex == kVsNeedleTex)
				vs_needle(element);
			if (tex == kStarBar || tex == kProgFill)
				score_lead_from(element, tex);
			if (is_vocal_note(tex))
				vocal_note(element, tex);
			else if (is_vocal_now(tex))
				vocal_now(element, tex);
			else if (tex == kVSpGlow || tex == kVSpGlow2)   // 2.12: the top glow and the one under the lyrics
			{
				uw_glow_widen(element);
				vocal_sp_glow(element);
			}
			else if (tex == kWhiteTex)
				vocal_phrase_marker(element);
			else if (tex == kVSpFill)
				vocal_sp_segment(element);
			else if (tex == kVPaint)
				vocal_paint(element);
			else if (is_fill_tex(tex))
				vocal_fill(element);
			else if (is_swell_tex(tex))
				vocal_swell(element);
			else if (tex == kVRingTex[0] || tex == kVRingTex[1] || tex == kVRingTex[2])
				vocal_ring(element, tex == kVRingTex[0] ? 0 : (tex == kVRingTex[1] ? 1 : 2));
			else if (tex == kVNowHalo || tex == kVSpBg)   // 2.08 the SP line halo, 2.09 the blue SP highway: in with the flag
				vocal_sp_glow(element);
			else if (tex == kVNowGHalo)   // 2.09: the green line's glow, out in star power
				vocal_sp_glow(element, true);
			else if (tex == kVStarSpr)   // 2.10: the star power star (a sprite: the DE's particles cannot spin); 2.22: only while singing
				vocal_sp_star(element);
			else if (tex == kVSpkSrc)
				vocal_spoken_note(element);
			else if (tex == kVSpk[0] || tex == kVSpk[1] || tex == kVSpk[2] || tex == kVSpk[3])
				vocal_spoken_piece(element, tex == kVSpk[0] ? 0 : tex == kVSpk[1] ? 1 : tex == kVSpk[2] ? 2 : 3);
			else if (tex == kVGetReady)
			{
				// 1.91: WoR's "Get Ready!", shown while WoR_HUD_vocal_get_ready holds WoR_HUD_get_ready at 1 (abrupt, no fade)
				const uint8_t *g = find_symbol(kGetReadyFlag);
				set_alpha(element, g && *reinterpret_cast<const int32_t *>(g + 0xc) != 0 ? 1.0f : 0.0f);
			}
			for (const Grow &g : g_grow)
				if (g.e == element && g.t0 > 0.0)
				{
					bulb_frame(element);
					break;
				}
			const float w = f32(element, kElementDims);
			if (fabsf(w - kBNeedleDims) < 0.01f && fabsf(f32(element, kElementDims + 4) - kBNeedleDims) < 0.01f)
				battle_needle(element);
			// the attack cards are placed by script (tools/wor_battle.py WoR_HUD_battlecards_place, run after
			// guitar_battle's update_battlecards_add / _remove)
		}
		if (element)
			for (StarPower &s : g_tubes)
				if (element == s.clip)
				{
					g_spp = &s;
					sp_frame();
					break;
				}
		if (!g_script_swaps_done)
			script_swaps_try();
		if (!g_uw_spawn_done)
			uw_spawn_try();
		if (g_uw_spawn)
		{
			// our widened vocal window live (its notes seen in the last 3 s): the screen's edge, else the engine's
			const bool live = g_uw_win && g_uw_win == g_vwin && now() - g_vwin_t < 3.0;
			g_uw_kill_note = live ? g_uw_kill_x : 0.0;
			g_uw_kill_lyric = live ? g_uw_kill_x : 1e30;
		}
		g_element_update(element, edx);
		// 1.52 (user 2026-10-23: the versus streak appeared at its size, then flashed back to the 4-digit minimum): a new
		// number re-lays the text block out at its desc scale inside the update, after the check above, so that frame
		// drew at the minimum. Sized again once the update is done.
		if (element)
			vs_streak_size(element);
	}
