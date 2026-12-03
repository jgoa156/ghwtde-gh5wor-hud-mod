// rock needle on WoR LED art, battle tube, band bulb, versus needle and streak.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	// ---- 1.30, rock needle on the WoR LED art: the DE's needle path (0x3205f550) reaches the colour changes at 30% / 71%
	// of its length, our tube's LED art at other points. Swapping that script froze the game (1.28), so the needle's
	// position (set by the script every frame) is remapped here: DE path -> health segment -> our knots. The needle is
	// the only child of the anchor container whose scale is kNeedleAX / kNeedleAY (unique in the HUD).
	bool g_needle_logged = false;

	// one anchor type: its scale (finds it), the needle texture, the DE's path knots and ours (anchor units)
	bool remap_on(void *anchor, float ax, float ay, uint32_t tex, const float (&de)[4][2], const float (&wor)[4][2],
	              bool &logged, const char *what)
	{
		if (fabsf(f32(anchor, kElementScale) - ax) > 1e-3f || fabsf(f32(anchor, kElementScale + 4) - ay) > 1e-3f)
			return false;
		void *needle = nullptr, *src = nullptr;
		for (void *c = *reinterpret_cast<void **>(field(anchor, kElementFirstChild)); c;
		     c = *reinterpret_cast<void **>(field(c, kElementNextSibling)))
			(texture_of(c) == tex ? needle : src) = c;
		if (!needle || !src)
			return true;
		// 1.99 (user 2026-11-09: "remove the rockmeter needle from practice mode as well"): practice can't fail, so
		// no needle in game_mode training (the DE's "gamemode: training, practice: 1"); other modes keep the DE's alpha
		{
			const uint8_t *gm = find_symbol(0x8320d478 /* game_mode */);
			if (gm && *reinterpret_cast<const uint32_t *>(gm + 0xc) == 0x2aed7570 /* training */)
			{
				set_alpha(needle, 0.0f);
				static bool practice_logged = false;
				if (!practice_logged)
				{
					practice_logged = true;
					log("%s: hidden in practice (game_mode training)", what);
				}
				return true;
			}
		}
		const float y = f32(src, kElementPos + 4);       // where the DE put its (invisible) needle
		int i = 0;
		while (i < 2 && y < de[i + 1][1])
			++i;
		const float dy = de[i + 1][1] - de[i][1];
		float t = dy != 0.0f ? (y - de[i][1]) / dy : 0.0f;
		// 1.84: the top segment may run 25% past the last stop: the battle needle script (wor_battle
		// NEEDLE_TOP_EXTRA) goes a little higher at full health; the DE's own path never passes its last knot
		const float t_max = i == 2 ? 1.25f : 1.0f;
		t = t < 0.0f ? 0.0f : t > t_max ? t_max : t;
		f32(needle, kElementPos) = wor[i][0] + (wor[i + 1][0] - wor[i][0]) * t;
		f32(needle, kElementPos + 4) = wor[i][1] + (wor[i + 1][1] - wor[i][1]) * t;
		if (!logged)
		{
			logged = true;
			log("%s: remapped on the WoR LED art (DE y %.1f -> segment %d)", what, y, i);
		}
		return true;
	}

	// 1.35: the multi-highway layouts' per-player rock tubes (tools/wor_mp.py) use the DE's 2-player needle path; 1.45:
	// they are the 1-player tube, with one anchor per DE path (1 instrument highway: the 1-player one; 2; 3 or more)
	bool g_mp_needle_logged = false, g_mp3_needle_logged = false;

	void needle_remap(void *anchor)
	{
		if (!remap_on(anchor, kNeedleAX, kNeedleAY, kNeedleTex, kNeedleDE, kNeedleWoR, g_needle_logged, "rock needle") &&
		    !remap_on(anchor, kMpNeedleAX, kMpNeedleAY, kMpNeedleTex, kMpNeedleDE, kMpNeedleWoR, g_mp_needle_logged,
		              "2-highway rock needle"))
			remap_on(anchor, kMp3NeedleAX, kMp3NeedleAY, kMpNeedleTex, kMp3NeedleDE, kMp3NeedleWoR, g_mp3_needle_logged,
			         "3-highway rock needle");
	}

	// ---- 1.33, battle rock tube (tools/wor_battle.py): the DE turns each player's HUD2D_rock_needle by health
	// (0x465ab0, A = 74 with the game mode flag 0xc0d40e set, else 42): it lights HUD2D_rock_lights_green past +A/3 and
	// lights_red past -A/3, so a positive angle is high health: health = 1 + angle / A, 0..2 (1.34; 1.33 had it upside
	// down). In our battle layout that element is an invisible stand-in at the tube's health-0 stop, and our needle
	// (WoR_HUD_bneedle, a sibling in the same rock container) slides up the tube from it on the WoR LED stops (kBNeedleD,
	// layout units).
	double g_battle_seen = -100.0;
	double g_vs_seen = -100.0;          // 1.39: our versus needle last updated (2-player WoR HUD up)
	double g_mp_seen = -100.0;          // 1.53: a multiplayer star power tube's level source last updated (band HUD up)
	bool g_bneedle_logged = false;
	float g_brot_lo = 1e9f, g_brot_hi = -1e9f;
	int g_brange_logs = 0;

	uint32_t id_of(void *e) { return *reinterpret_cast<uint32_t *>(field(e, kElementId)); }

	void battle_needle(void *needle)
	{
		void *parent = *reinterpret_cast<void **>(field(needle, kElementParent));
		if (!parent || texture_of(needle) != kBNeedleTex)
			return;
		void *src = nullptr;
		for (void *c = *reinterpret_cast<void **>(field(parent, kElementFirstChild)); c && !src;
		     c = *reinterpret_cast<void **>(field(c, kElementNextSibling)))
			if (id_of(c) == kBNeedleId[0] || id_of(c) == kBNeedleId[1])
				src = c;
		if (!src)
			return;
		g_battle_seen = now();
		const float *swing = reinterpret_cast<const float *>(kNeedleSwing);
		const float a = *reinterpret_cast<const uint8_t *>(kModeFlag) ? swing[0] : swing[1];
		const bool p2 = id_of(src) == kBNeedleId[1];
		const float deg = f32(src, kElementRot) * 57.2957795f;   // 0x465ab0: the same formula for both players
		float h = 1.0f + deg / a;
		static bool s_side_logged[2] = {};
		if (!s_side_logged[p2] && (deg > 5.0f || deg < -5.0f))
		{
			s_side_logged[p2] = true;
			log("battle needle P%d: deg %.1f -> health %.2f", p2 ? 2 : 1, deg, 1.0f + deg / a);
		}
		h = h < 0.0f ? 0.0f : h > 2.0f ? 2.0f : h;
		const int i = h < 2.0f / 3.0f ? 0 : h < 4.0f / 3.0f ? 1 : 2;
		float t = (h - i * (2.0f / 3.0f)) * 1.5f;
		t = t < 0.0f ? 0.0f : t > 1.0f ? 1.0f : t;
		// 1.50: the tween target too (user 2026-10-23: the needle stayed at its health-1 spot whatever the LEDs showed;
		// since 1.41 move_2d_elements_to_default tweens the battle pieces to their defaults, and an element under a tween
		// is put back on its target every frame, overwriting the position written here)
		// 1.51: through SetPos (immediate), like every other piece the plugin moves: a raw write isn't redrawn (user test of
		// 1.50: the needle still stayed put while the log tracked health). Nothing else dirties our needle in battle (the
		// stand-in only turns), so the element kept drawing where it was when the container's fade-in ended
		const float nx = f32(src, kElementPos) + kBNeedleD[i][0] + (kBNeedleD[i + 1][0] - kBNeedleD[i][0]) * t;
		const float ny = f32(src, kElementPos + 4) + kBNeedleD[i][1] + (kBNeedleD[i + 1][1] - kBNeedleD[i][1]) * t;
		if (fabsf(f32(needle, kElementPos) - nx) > 0.01f || fabsf(f32(needle, kElementPos + 4) - ny) > 0.01f ||
		    fabsf(f32(needle, kElementPosTarget) - nx) > 0.01f || fabsf(f32(needle, kElementPosTarget + 4) - ny) > 0.01f)
		{
			reinterpret_cast<SetPosFn>(kSetPos)(needle, nullptr, nx, ny, 1);
			f32(needle, kElementPosTarget) = nx;        // 1.50: and the tween target (move_2d_elements_to_default)
			f32(needle, kElementPosTarget + 4) = ny;
		}
		if (!g_bneedle_logged)
		{
			g_bneedle_logged = true;
			log("battle needle: stand-in %08x at (%.1f, %.1f), rot %.2f deg, swing %.0f -> health %.2f",
			    id_of(src), f32(src, kElementPos), f32(src, kElementPos + 4), deg, a, h);
		}
		// 1.38: tracking log (user test 2026-10-22: red LED lit with the needle up at the red / yellow boundary): once
		// a second, the DE's angle, our health and zone, and the DE-driven siblings' alphas (its LED / BG layers)
		static double s_track_t = 0.0;
		static int s_track_logs = 0;
		if (s_track_logs < 120 && g_battle_seen - s_track_t >= 1.0)
		{
			s_track_t = g_battle_seen;
			++s_track_logs;
			char buf[256];
			int n = snprintf(buf, sizeof(buf), "battle track: deg %.1f health %.2f zone %d t %.2f | alphas", deg, h, i, t);
			for (void *c = *reinterpret_cast<void **>(field(parent, kElementFirstChild)); c && n < 240;
			     c = *reinterpret_cast<void **>(field(c, kElementNextSibling)))
				if (c != needle && c != src && f32(c, kElementAlpha) > 0.01f)
					n += snprintf(buf + n, sizeof(buf) - n, " %08x=%.2f", texture_of(c), f32(c, kElementAlpha));
			log("%s", buf);
		}
		if ((deg < g_brot_lo - 2.0f || deg > g_brot_hi + 2.0f) && g_brange_logs < 24)
		{
			g_brot_lo = deg < g_brot_lo ? deg : g_brot_lo;
			g_brot_hi = deg > g_brot_hi ? deg : g_brot_hi;
			++g_brange_logs;
			log("battle needle: rot range now %.1f .. %.1f deg (swing %.0f)", g_brot_lo, g_brot_hi, a);
		}
	}

	// 1.40: the band bulb's popup; 1.58: WoR's (HUD_setup_band_mult_animation): it slides out from behind the score box
	// (from its spot + kBulbFrom at kBulbFromScale) in kBulbPopupTime, the orange glow sprite next to it flashing
	// 1.96 (user 2026-11-08: "the lightbulb needs an equivalent fade out effect just like fade in"): WoR's hide_band_mult is
	// the same 0.3 s move back to hide_pos (+118, +32) at hide_scale 0.5 (ghwor hud_widgets HUD_setup_band_mult_animation);
	// the DE blanks the bulb at once. `out`: the popup played backwards, the bulb texture kept until it ends, then blank
	// next: the texture the hide ends on (the DE's blank, or the next bulb, which then grows out)
	struct Grow { void *e = nullptr, *glow = nullptr; double t0 = 0.0; float sx = 1.0f, sy = 1.0f, x = 0.0f, y = 0.0f; bool out = false;
	              uint32_t next = 0; };
	Grow g_grow[4];
	bool g_bulb_blanking = false;   // our own blank write at the end of the hide (the texture hook lets it through)

	// the bulb's glow sibling (texture kBandBulbGlow, same parent)
	void *bulb_glow_of(void *e)
	{
		void *parent = *reinterpret_cast<void **>(field(e, kElementParent));
		if (!parent)
			return nullptr;
		for (void *c = *reinterpret_cast<void **>(field(parent, kElementFirstChild)); c;
		     c = *reinterpret_cast<void **>(field(c, kElementNextSibling)))
			if (texture_of(c) == kBandBulbGlow)
				return c;
		return nullptr;
	}

	void bulb_grow(void *e, bool out = false)
	{
		Grow *slot = &g_grow[0];
		for (Grow &g : g_grow)
			if (g.e == e || !g.e)
			{
				slot = &g;
				break;
			}
		if (slot->e != e)
		{
			slot->sx = f32(e, kElementScale);
			slot->sy = f32(e, kElementScale + 4);
			slot->x = f32(e, kElementPos);
			slot->y = f32(e, kElementPos + 4);
			slot->glow = bulb_glow_of(e);
		}
		slot->e = e;
		slot->t0 = now();
		slot->out = out;
	}

	void bulb_frame(void *e)
	{
		for (Grow &g : g_grow)
		{
			if (g.e != e || g.t0 <= 0.0)
				continue;
			const double u = (now() - g.t0) / kBulbPopupTime;
			float k = 1.0f, flash = 0.0f;
			if (u < 1.0)
			{
				const float x = static_cast<float>(u);
				k = x * x * (3.0f - 2.0f * x);                    // smooth start and stop
				flash = 1.0f - x;
				if (g.out)
					k = 1.0f - k, flash = 0.0f;                   // the hide: back behind the score box, no flash
			}
			else
			{
				g.t0 = 0.0;
				if (g.out)
				{
					// hidden: put the texture the DE asked for on (blank, or the next bulb), then the bulb back to its spot
					// and size for the next show; a next bulb grows out right away
					const uint32_t next = g.next ? g.next : kBlankTex;
					g.out = false, g.next = 0;
					g_bulb_blanking = true;
					set_texture(e, next);
					g_bulb_blanking = false;
					if (next != kBlankTex)
					{
						g.t0 = now();
						continue;   // u = 0 next frame: the new bulb starts hidden behind the score box
					}
				}
			}
			const float s = kBulbFromScale + (1.0f - kBulbFromScale) * k;
			const float px = g.x + kBulbFrom[0] * (1.0f - k), py = g.y + kBulbFrom[1] * (1.0f - k);
			reinterpret_cast<SetScaleFn>(kSetScale)(e, nullptr, g.sx * s, g.sy * s, 0, 0);
			reinterpret_cast<SetPosFn>(kSetPos)(e, nullptr, px, py, 1);
			if (g.glow)
			{
				reinterpret_cast<SetScaleFn>(kSetScale)(g.glow, nullptr, g.sx * s, g.sy * s, 0, 0);
				reinterpret_cast<SetPosFn>(kSetPos)(g.glow, nullptr, px, py, 1);
				set_alpha(g.glow, flash);
			}
		}
	}

	// 1.38, versus needle (tools/wor_versus.py): the DE turns the needle only -51.5..51.5 deg, short of the WoR dial's
	// ends. Its angle goes to a hidden twin (a sibling with dims kVsNeedleSrcDims); the visible needle takes it x K.
	bool g_vs_needle_logged = false;

	void vs_needle(void *needle)
	{
		void *parent = *reinterpret_cast<void **>(field(needle, kElementParent));
		if (!parent)
			return;
		for (void *c = *reinterpret_cast<void **>(field(parent, kElementFirstChild)); c;
		     c = *reinterpret_cast<void **>(field(c, kElementNextSibling)))
		{
			if (c == needle || fabsf(f32(c, kElementDims) - kVsNeedleSrcDims) > 0.01f ||
			    fabsf(f32(c, kElementDims + 4) - kVsNeedleSrcDims) > 0.01f)
				continue;
			f32(needle, kElementRot) = f32(c, kElementRot) * kVsNeedleK;
			g_vs_seen = now();
			if (!g_vs_needle_logged)
			{
				g_vs_needle_logged = true;
				log("versus needle: twin found, angle x %.2f", kVsNeedleK);
			}
			return;
		}
	}

	// 1.48: the versus score boxes' note streak, sized by its digit count (the desc's fit settings do nothing in game;
	// user 2026-10-23: 2 digits far too small at the fixed 4-digit size)
	void vs_streak_size(void *element)
	{
		for (int p = 0; p < 2; ++p)
			if (fabsf(f32(element, kElementZ) - kVsStreakZ[p]) < 1e-5f)
			{
				int s = g_streak[p], digits = 1;
				while (s >= 10)
					s /= 10, ++digits;
				float k = kVsStreakK4 * 4.0f / digits;
				k = k > kVsStreakKMax ? kVsStreakKMax : k;
				if (fabsf(f32(element, kElementScale) - k) > 1e-4f)
					reinterpret_cast<SetScaleFn>(kSetScale)(element, nullptr, k, k, 0, 0);
			}
	}
