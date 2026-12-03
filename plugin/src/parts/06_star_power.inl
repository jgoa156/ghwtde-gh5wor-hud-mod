// star power: smooth fill, GH5 lifecycle effects, score box effects.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	// ---- star power: smooth fill and GH5's lifecycle effects
	using TubeUpdateFn = void(__fastcall *)(void *widget, void *edx, void *value, void *event);
	using ElementUpdateFn = void(__fastcall *)(void *element, void *edx);
	using SetPosFn = void(__fastcall *)(void *element, void *edx, float x, float y, int flag);
	using SetScaleFn = void(__fastcall *)(void *element, void *edx, float x, float y, int a, int b);
	using SetDimsFn = void(__fastcall *)(void *element, void *edx, float w, float h, int flag);
	TubeUpdateFn g_tube_update = nullptr;
	using VocalTickFn = void(__fastcall *)(void *vocal, void *edx);
	VocalTickFn g_vocal_tick = nullptr;
	using SetRgbaFn = void(__fastcall *)(void *element, void *edx, uint32_t rgba, int now);
	ElementUpdateFn g_element_update = nullptr;
	bool g_tube_logged = false;

	bool is_tube_texture(uint32_t t)
	{
		return is_our_fill(t) || t == kSpFull || t == kSpFullB || is_plasma(t);
	}

	float &f32(void *e, size_t off) { return *reinterpret_cast<float *>(field(e, off)); }

	// alpha: current 0x94, tween target 0xd8 (element tween 0x5a21d0); 0x400 = recompute on the next update
	void set_alpha(void *e, float a)
	{
		if (f32(e, kElementAlpha) == a && f32(e, kElementAlpha + 0x44) == a)
			return;
		f32(e, kElementAlpha) = a;
		f32(e, kElementAlpha + 0x44) = a;
		*reinterpret_cast<uint32_t *>(field(e, 8)) |= 0x400;
	}

	void set_texture(void *e, uint32_t t)
	{
		if (texture_of(e) != t)
			reinterpret_cast<SetTextureFn>(kSetTexture)(e, nullptr, t);
	}

	// 1.47: the tube fill's textures are shipped above their art size (wor_1g.SP_TEX_SS / SP_PLASMA_SS) and a texture
	// change sizes the sprite to the new texture (user 2026-10-23: a 2-4x fill, cut by the clip window, its lightning
	// blown up): the fill keeps the 64x256 art dims its scale is made for
	void set_tube_texture(void *e, uint32_t t)
	{
		set_texture(e, t);
		if (f32(e, kElementDims) != 64.0f || f32(e, kElementDims + 4) != 256.0f)
			reinterpret_cast<SetDimsFn>(kSetDims)(e, nullptr, 64.0f, 256.0f, 0);
	}

	struct StarPower
	{
		void *clip = nullptr, *fill = nullptr, *parent = nullptr;
		void *glow[3] = {};    // bottom glow, cap (white), cap (colour)
		void *burst[3] = {};
		void *star_bar = nullptr, *star_lead = nullptr, *prog_fill = nullptr, *prog_lead = nullptr, *star_fire = nullptr;
		void *feather[kFeathers] = {};   // soft fill top: clip windows above the level, each with a faded fill copy
		int feathers = 0;
		bool effects = false;  // effect sprites found and the alpha field checked
		float level = 0.0f;    // displayed level (glides between the DE's updates)
		float target = 0.0f;   // the DE's latest level
		float from = 0.0f;     // glide start
		double glide_t0 = 0.0, glide_dur = 0.0, last_update = 0.0;
		bool ready = false, seen = false;
		double burst_t0 = -1.0;
		float rot = 0.0f;       // 1.53: the tube's ancestors' rotation (radians; 0 on the 1-player tube)
		float fill_rot0 = 0.0f; // the fill's own rotation from the desc
	};
	// 1.40: one state per tube (the multiplayer tubes are copies of the 1-player tube, tools/wor_mp.py sp_desc); the
	// engine below works on the current one (g_sp), picked by the update hooks
	constexpr int kTubes = 8;   // 1.55: was 4 (3 band tubes + the hidden 1-player one + vocals could recycle a live slot)
	StarPower g_tubes[kTubes];
	StarPower *g_spp = &g_tubes[0];
#define g_sp (*g_spp)

	bool any_star_bar()
	{
		for (const StarPower &s : g_tubes)
			if (s.star_bar)
				return true;
		return false;
	}

	void tube_set(void *clip, void *fill, float level, bool charged);
	void mp_tube_source(void *src);

	// the tube whose clip window this is, or a free / stale slot for a new one
	StarPower *tube_for(void *clip)
	{
		for (StarPower &s : g_tubes)
			if (s.clip == clip)
				return &s;
		for (StarPower &s : g_tubes)
			if (!s.clip)
				return &s;
		StarPower *oldest = &g_tubes[0];
		for (StarPower &s : g_tubes)
			if (s.last_update < oldest->last_update)
				oldest = &s;
		return oldest;
	}
	LARGE_INTEGER g_qpf = {};

	double now()
	{
		LARGE_INTEGER c;
		QueryPerformanceCounter(&c);
		return static_cast<double>(c.QuadPart) / static_cast<double>(g_qpf.QuadPart);
	}

	void level_point(float level, float &x, float &y)
	{
		const float f = level * kLevelSteps;
		int i = static_cast<int>(f);
		i = i < 0 ? 0 : i >= kLevelSteps ? kLevelSteps - 1 : i;
		const float t = f - i;
		x = kLevelPt[i][0] + (kLevelPt[i + 1][0] - kLevelPt[i][0]) * t;
		y = kLevelPt[i][1] + (kLevelPt[i + 1][1] - kLevelPt[i][1]) * t;
	}

	// a new clip window (new song / HUD): find the effect sprites among its siblings by their texture names
	void discover(void *clip, void *fill)
	{
		g_sp = StarPower();
		g_sp.clip = clip;
		g_sp.fill = fill;
		g_sp.parent = *reinterpret_cast<void **>(field(clip, kElementParent));
		if (!g_sp.parent)
			return;
		for (void *a = g_sp.parent; a; a = *reinterpret_cast<void **>(field(a, kElementParent)))
			g_sp.rot += f32(a, kElementRot);
		g_sp.fill_rot0 = f32(fill, kElementRot);
		log("star power tube %p: ancestors' rotation %.3f deg", clip, g_sp.rot * 57.2957795f);
		int bursts = 0;
		for (void *e = *reinterpret_cast<void **>(field(g_sp.parent, kElementFirstChild)); e;
		     e = *reinterpret_cast<void **>(field(e, kElementNextSibling)))
		{
			const uint32_t t = texture_of(e);
			for (int k = 0; k < 3; ++k)
				if (t == kGlowTex[k])
					g_sp.glow[k] = e;
			if (t == kBall[0] && bursts < 3)
				g_sp.burst[bursts++] = e;
			if (t == kStarBar)
				g_sp.star_bar = e;
			else if (t == kStarLead)
				g_sp.star_lead = e;
			else if (t == kProgFill)
				g_sp.prog_fill = e;
			else if (t == kProgLead)
				g_sp.prog_lead = e;
			else if (t == kStarFire[0])
				g_sp.star_fire = e;
			void *child = *reinterpret_cast<void **>(field(e, kElementFirstChild));
			if (e != clip && child && texture_of(child) == kSpFull && g_sp.feathers < kFeathers)
				g_sp.feather[g_sp.feathers++] = e;
		}
		bool ok = bursts == 3;
		for (void *g : g_sp.glow)
			ok = ok && g && f32(g, kElementAlpha) == 0.0f;       // the desc starts them hidden
		ok = ok && f32(g_sp.parent, kElementAlpha) == 1.0f;       // and their container visible
		g_sp.effects = ok;
		log("star power effects: %s (glows %p %p %p, bursts %d, feathers %d)", ok ? "found" : "not found, fill only",
		    g_sp.glow[0], g_sp.glow[1], g_sp.glow[2], bursts, g_sp.feathers);
		log("score box effects: star bar %p lead %p, song line %p lead %p, star fire %p", g_sp.star_bar, g_sp.star_lead,
		    g_sp.prog_fill, g_sp.prog_lead, g_sp.star_fire);
	}

	float level_y(float level)
	{
		if (level <= 0.5f)
			return kLevel0 + (kLevel50 - kLevel0) * (level / 0.5f);
		return kLevel50 + (kLevel100 - kLevel50) * ((level - 0.5f) / 0.5f);
	}

	// a window's children don't take the rotation of the window's ancestors (the band tubes turn -+3.1 deg on 2
	// highways, -+7.1 on 3), so the fill gets that rotation added, its offset in the window is turned by it, and the
	// window grows by kRotMargin so the turned fill isn't cut (1.53). On the 1-player tube rot is 0.
	constexpr float kRotMargin = 40.0f;

	// a sprite's rotation is tweened every frame from its current angle (+0xd0) to its target (+0x114, SetRot 0x5a1970):
	// write both and the recompute flag, like set_alpha (1.60)
	void set_rot(void *e, float rad)
	{
		if (f32(e, kElementRot) == rad && f32(e, kElementRotTarget) == rad)
			return;
		f32(e, kElementRot) = rad;
		f32(e, kElementRotTarget) = rad;
		*reinterpret_cast<uint32_t *>(field(e, 8)) |= 0x400;
	}

	// 2.00 (user 2026-11-10, band: "it spills a little bit out in the bottom" on every highway): on a turned (band) tube
	// the fill's anchor moves kMpFillLift up along the tube axis (level 0 -> 1), so its bottom arc stays in the glass
	void fill_anchor(float &x, float &y)
	{
		x = kFillX, y = kFillY;
		if (g_sp.rot == 0.0f)
			return;
		float x0, y0, x1, y1;
		level_point(0.0f, x0, y0);
		level_point(1.0f, x1, y1);
		const float len = sqrtf((x1 - x0) * (x1 - x0) + (y1 - y0) * (y1 - y0));
		if (len > 1e-3f)
			x += (x1 - x0) / len * kMpFillLift, y += (y1 - y0) / len * kMpFillLift;
	}

	// only the main clip window grows downwards, and on a turned tube its top moves by the turn so its
	// (screen-horizontal) cut passes through the level at the window's centre, where the cap glow sits (1.55)
	void place_in_window(void *win, void *fill, float top, float h, bool grow_bottom)
	{
		const auto set_pos = reinterpret_cast<SetPosFn>(kSetPos);
		const auto set_dims = reinterpret_cast<SetDimsFn>(kSetDims);
		const float r = g_sp.rot;
		const float m = r != 0.0f ? kRotMargin : 0.0f, wx = kClipX - m;
		const float c = cosf(r), s = sinf(r);
		const float t = top + (kClipX + 0.5f * kClipW - wx) * s / c;
		const float hh = h > 0.0f ? h + (top - t) + (grow_bottom ? m : 0.0f) : 0.0f;
		set_dims(win, nullptr, kClipW + 2.0f * m, hh > 0.0f ? hh : 0.0f, 0);
		set_pos(win, nullptr, wx, t, 1);
		float fx, fy;
		fill_anchor(fx, fy);
		const float dx = fx - wx, dy = fy - t;
		if (m != 0.0f)
			set_rot(fill, g_sp.fill_rot0 + r);
		set_pos(fill, nullptr, dx * c - dy * s, dx * s + dy * c, 1);
	}

	constexpr float kEdgeCutDrop = 2.3f;   // the fill's hard cut sits this far under the level, inside the edge sprite's opaque band

	// the cap glow's centre sits this far (fraction of kFeatherH) inside the fill top, like WoR's band
	constexpr float kCapUp = -0.08f;

	// the tube axis' x shift per canvas unit of y (from the level points around `level`)
	float axis_slope(float level)
	{
		float x0, y0, x1, y1;
		level_point(level < 0.95f ? level : 0.95f, x0, y0);
		level_point(level < 0.95f ? level + 0.05f : 1.0f, x1, y1);
		return y1 != y0 ? (x1 - x0) / (y1 - y0) : 0.0f;
	}

	// the feather windows (desc sp_feather*) stay zero-high: 1.65-1.78 used them for a domed / soft fill top, 1.80's
	// edge sprite (glow[0]) draws that top now. They stay in the desc because our_tube_clip() finds our tubes by them
	void hide_feathers()
	{
		const auto set_dims = reinterpret_cast<SetDimsFn>(kSetDims);
		for (int k = 0; k < g_sp.feathers; ++k)
			set_dims(g_sp.feather[k], nullptr, kClipW, 0.0f, 0);
	}

	// the clip window's top edge is the displayed level (none at 0, unclipped at 100%); it keeps its bottom
	void place_fill()
	{
		const float level = g_sp.level, bottom = kClipY + kClipH;
		const float top = level >= 0.999f ? kClipY : level <= 0.001f ? bottom : level_y(level) + kEdgeCutDrop;
		place_in_window(g_sp.clip, g_sp.fill, top, bottom - top, true);
	}

	// the star bar's and the song line's dots (WoR's HUD_star_lead): comets with the dot at kCometHead of their width,
	// placed on the tip of the bar the DE grows (scale / dims set by its own scripts); the star's fire glow loop + swell
	void place_star_lead(void *bar, void *lead)
	{
		const float w = f32(bar, kElementDims) * f32(bar, kElementScale);
		const float x = f32(bar, kElementPos) + w - (kCometHead - 0.5f) * 64.0f * kStarLeadS;
		reinterpret_cast<SetPosFn>(kSetPos)(lead, nullptr, x, f32(bar, kElementPos + 4), 1);
		set_alpha(lead, w > 2.0f ? 1.0f : 0.0f);
	}

	void place_prog_lead(void *fill, void *lead)
	{
		const float w = f32(fill, kElementDims);
		const float x = f32(fill, kElementPos) + w - (kCometHead - 0.5f) * 64.0f * kProgLeadS;
		reinterpret_cast<SetPosFn>(kSetPos)(lead, nullptr, x, f32(fill, kElementPos + 4) + f32(fill, kElementDims + 4) * 0.5f, 1);
		set_alpha(lead, w > 2.0f ? 1.0f : 0.0f);
	}

	void *sibling_with(void *e, uint32_t tex)
	{
		void *parent = *reinterpret_cast<void **>(field(e, kElementParent));
		if (!parent)
			return nullptr;
		for (void *s = *reinterpret_cast<void **>(field(parent, kElementFirstChild)); s;
		     s = *reinterpret_cast<void **>(field(s, kElementNextSibling)))
			if (s != e && texture_of(s) == tex)
				return s;
		return nullptr;
	}

	// 1.54 (user 2026-10-26: no glowing balls on the star bar / song line in band and vocals): the dots were only
	// placed for the score box found next to the 1-player tube; the band layouts' score box has nothing driving it.
	// Every star bar / song line now places its own sibling dot from its own update.
	double g_score_seen = -100.0;        // 1.56: one of our score boxes updated (vocals: no tube marks the HUD as ours)

	bool g_score_marked = false;

	void score_lead_from(void *element, uint32_t tex)
	{
		g_score_seen = now();
		// the first score box update: gameplay has started (also for a vocalist, who has no star power tube)
		if (!g_score_marked)
		{
			g_score_marked = true;
			gameplay_marker("first score box update");
			watch_crashes();
		}
		if (tex == kStarBar)
		{
			if (void *lead = sibling_with(element, kStarLead))
				place_star_lead(element, lead);
		}
		else if (void *lead = sibling_with(element, kProgLead))
			place_prog_lead(element, lead);
	}

	void place_score_effects(double t)
	{
		if (g_sp.star_bar && g_sp.star_lead)
			place_star_lead(g_sp.star_bar, g_sp.star_lead);
		if (g_sp.prog_fill && g_sp.prog_lead)
			place_prog_lead(g_sp.prog_fill, g_sp.prog_lead);
		if (g_sp.star_fire)
		{
			set_texture(g_sp.star_fire, kStarFire[static_cast<long long>(t * kFireFps) % (sizeof(kStarFire) / sizeof(kStarFire[0]))]);
			set_alpha(g_sp.star_fire, kFireBase + kFireAmp * static_cast<float>(sin(t * 6.2831853 * kFireHz)));
		}
	}

	// every frame (from the clip window's own update, game thread)
	void sp_frame()
	{
		if (*reinterpret_cast<void **>(field(g_sp.clip, kElementFirstChild)) != g_sp.fill ||
		    !is_tube_texture(texture_of(g_sp.fill)))
		{
			g_sp = StarPower();   // not our window any more
			return;
		}
		const double t = now();
		if (g_sp.glide_dur > 0.0)
		{
			const double u = (t - g_sp.glide_t0) / g_sp.glide_dur;
			g_sp.level = u >= 1.0 ? g_sp.target : g_sp.from + (g_sp.target - g_sp.from) * static_cast<float>(u);
			if (u >= 1.0)
				g_sp.glide_dur = 0.0;
		}
		place_fill();
		place_score_effects(t);
		const bool shown = g_sp.level > 0.001f;
		if (g_sp.ready && shown)
			set_tube_texture(g_sp.fill, kPlasma[static_cast<long long>(t * kPlasmaFps) % (sizeof(kPlasma) / sizeof(kPlasma[0]))]);
		hide_feathers();
		if (!g_sp.effects)
			return;
		const auto set_pos = reinterpret_cast<SetPosFn>(kSetPos);
		float x, y;
		level_point(g_sp.level, x, y);
		const float cap_dy = -kCapUp * kFeatherH, cap_x = x + cap_dy * axis_slope(g_sp.level), cap_y = y + cap_dy;
		// 1.80 (user 2026-10-28: "the trapezoid is the top edge"): glow[0] is the charging fill's soft, sloped top edge
		// (tools/wor_1g.py edge_texture, normal blend over the fill): centred on the tube axis at the level, charging only
		// (the charged plasma moves, the top glow covers that edge)
		const bool edge = shown && !g_sp.ready && g_sp.level < 0.999f;
		// 1.90 (user 2026-11-06: "two rectangles together, unaligned"): on the glass walls' centre line at the level's
		// height (the level path slants 0.556 against the walls' 0.505, up to 6 units off at the top)
		// 1.98 (user 2026-11-08: a tab stuck out of the glass's top right under the divider): the glass tapers (~21.8
		// units wide at the bottom, ~17 at the divider), the edge kept its bottom width; now centred and as wide as the
		// fill at the level (kEdgeFit, measured off the built fill texture by tools/gen_plugin_names.py)
		if (edge)
		{
			const float u = (g_sp.level < 0.0f ? 0.0f : g_sp.level > 1.0f ? 1.0f : g_sp.level) * kLevelSteps;
			const int i = static_cast<int>(u) < kLevelSteps ? static_cast<int>(u) : kLevelSteps - 1;
			const float f = u - i;
			const float ex = kEdgeFit[i][0] + (kEdgeFit[i + 1][0] - kEdgeFit[i][0]) * f;
			const float ek = kEdgeFit[i][1] + (kEdgeFit[i + 1][1] - kEdgeFit[i][1]) * f;
			set_pos(g_sp.glow[0], nullptr, ex, y, 1);
			reinterpret_cast<SetScaleFn>(kSetScale)(g_sp.glow[0], nullptr, kEdgeSX * ek, kEdgeSY, 0, 0);
		}
		set_alpha(g_sp.glow[0], edge ? 1.0f : 0.0f);
		// the curved cap (WoR's tube needle arc) rides the fill's top once ready; none while charging (WoR footage)
		for (int k = 1; k < 3; ++k)
		{
			if (shown)
				set_pos(g_sp.glow[k], nullptr, cap_x, cap_y, 1);
			set_alpha(g_sp.glow[k], shown && g_sp.ready ? kGlowAlpha[k] : 0.0f);
		}
		if (g_sp.burst_t0 >= 0.0)
		{
			const double dt = t - g_sp.burst_t0;
			const bool on = dt < kBurstEnd;
			const float fade = dt <= kBurstHold ? 1.0f : static_cast<float>(1.0 - (dt - kBurstHold) / (kBurstEnd - kBurstHold));
			for (int k = 0; k < 3; ++k)
			{
				if (on)
				{
					set_texture(g_sp.burst[k], kBall[(static_cast<int>(dt * kBallFps) + k * 5) % 16]);
					set_pos(g_sp.burst[k], nullptr, x + kBurstOff[k][0], y + kBurstOff[k][1], 1);
				}
				set_alpha(g_sp.burst[k], on ? fade : 0.0f);
			}
			if (!on)
				g_sp.burst_t0 = -1.0;
		}
	}
