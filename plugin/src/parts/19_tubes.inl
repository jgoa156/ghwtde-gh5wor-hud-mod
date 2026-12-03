// Fix 14 missing parents, the star power tube update, multiplayer tubes.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	// ---- Fix 14, missing parents (1.24): SetParent reads the parent it looked up without a null check, so a
	// CreateScreenElement whose parent id doesn't exist crashes the game (star power with 1.23). Such an element goes to
	// the root, hidden, and the ids are logged.
	// 1.41: under root_window, not parent 0. Parent 0 takes SetParent's parentless branch (the manager's top-level
	// list), and the game crashed right after it (the DE's custom_setlist_continue_helper, created by
	// setup_custom_setlist_helpers after custom_setlist_helper_container was destroyed: band -> face-off song list).
	using SetParentFn = void(__fastcall *)(void *element, void *edx, uint32_t parent);
	using FindElementFn = void *(__fastcall *)(void *manager, void *edx, uint32_t id);
	SetParentFn g_set_parent = nullptr;
	int g_missing_parents = 0;

	void __fastcall set_parent_hook(void *element, void *edx, uint32_t parent)
	{
		void *manager = *reinterpret_cast<void **>(kElementManager);
		auto find = reinterpret_cast<FindElementFn>(kFindElement);
		if (parent && manager && !find(manager, nullptr, parent))
		{
			uint32_t root = find(manager, nullptr, kRootWindow) ? kRootWindow : 0;
			if (g_missing_parents++ < 64)
				log("missing parent: element %08x asked for parent %08x (attached to %s, hidden)",
				    *reinterpret_cast<uint32_t *>(field(element, kElementId)), parent,
				    root ? "root_window" : "the root");
			g_set_parent(element, edx, root);
			*reinterpret_cast<float *>(field(element, kElementAlpha)) = 0.0f;
			*reinterpret_cast<float *>(field(element, kElementAlpha + 0x44)) = 0.0f;
			return;
		}
		g_set_parent(element, edx, parent);
	}

	// 1.44: our tube by its structure: the fill's clip window has feather windows beside it whose fill shows one of our
	// tube textures (the per-player tubes, wor_mp.sp_desc, kept the DE's texture names: the engine never took them over
	// and the DE's six segments showed, cut by the window's edge)
	bool our_tube_clip(void *clip)
	{
		void *parent = *reinterpret_cast<void **>(field(clip, kElementParent));
		if (!parent)
			return false;
		for (void *e = *reinterpret_cast<void **>(field(parent, kElementFirstChild)); e;
		     e = *reinterpret_cast<void **>(field(e, kElementNextSibling)))
		{
			void *child = *reinterpret_cast<void **>(field(e, kElementFirstChild));
			if (e != clip && child && is_tube_texture(texture_of(child)))
				return true;
		}
		return false;
	}
	int g_tube_rejects = 0;

	void __fastcall tube_update_hook(void *widget, void *edx, void *value, void *event)
	{
		g_tube_update(widget, edx, value, event);
		void **first = *reinterpret_cast<void ***>(field(widget, 0x1c));
		void **last = *reinterpret_cast<void ***>(field(widget, 0x20));
		if (!first || last - first < 6 || !first[0])
			return;
		void *fill = first[0];
		void *clip = *reinterpret_cast<void **>(field(fill, kElementParent));
		if (!clip)
			return;
		if (!is_tube_texture(texture_of(fill)))
		{
			if (!our_tube_clip(clip))
				return;
			if (g_tube_rejects++ < 4)
				log("star power fill: tube %p segment texture %08x taken over (not one of our names)", clip, texture_of(fill));
		}
		if (fabsf(f32(clip, kElementZ) - kMpSrcZ) < 1e-4f)
			return;   // 1.46: a multiplayer tube's level source (read every frame by mp_tube_source)
		const float lo = *reinterpret_cast<float *>(field(widget, 0xc)), hi = *reinterpret_cast<float *>(field(widget, 0x10));
		if (*reinterpret_cast<uint32_t *>(field(event, 4)) == kRefreshEvent || hi <= lo)
			return;   // texture refresh only: the last level stays
		float level = (**reinterpret_cast<float **>(value) - lo) / (hi - lo);
		level = level < 0.0f ? 0.0f : level > 1.0f ? 1.0f : level;
		// the game picked the _b texture (>= 50% or active), under our name or its own
		const bool charged = texture_of(fill) == kSpFill[1][1] || texture_of(fill) == kSpFill[1][0];
		const auto set_scale = reinterpret_cast<SetScaleFn>(kSetScale);
		for (void **p = first + 1; p < first + 6; ++p)
			if (*p)
				set_scale(*p, nullptr, 0.0f, 0.0f, 0, 0);
		tube_set(clip, fill, level, charged);
	}

	// any player (up to 4: band) in star power (the same DE query as the streak lights)
	bool star_power_on()
	{
		void *obj = *reinterpret_cast<void **>(kStarPower);
		if (!obj)
			return false;
		for (int p = 0; p < 4; ++p)
			if (reinterpret_cast<IsStarPowerFn>(kIsStarPower)(obj, nullptr, p))
				return true;
		return false;
	}

	// the 1-player engine on one tube: a new level / state from the DE (the widget hook, or a multiplayer tube's
	// level source)
	void tube_set(void *clip, void *fill, float level, bool charged)
	{
		g_spp = tube_for(clip);
		if (clip != g_sp.clip || fill != g_sp.fill)
			discover(clip, fill);
		// 1.70 (compare_wor 2026-10-28: active fill (50,111,120) vs WoR's (79,144,138)): the DE drops the _b texture once a
		// deployment drains below 50%, WoR keeps the charged plasma to the end. A charged meter only goes down by being
		// deployed, so the charged look stays until the tube is empty.
		// 1.86 (user 2026-10-30: quickplay showed the charged look at 25%): only while star power is really on; a
		// deployment that ended above 1% left the flag set, so the next phrase showed charged
		charged = charged || (g_sp.ready && level > 0.01f && star_power_on());
		// GH5's ready burst: the meter crosses into ready (not on the first update of a HUD, not on activation)
		if (g_sp.seen && charged && !g_sp.ready && level >= 0.49f && g_sp.effects)
			g_sp.burst_t0 = now();
		// GH5 jumps on phrase gains; small changes (whammy, drain: the DE updates ~10 times a second) glide over the
		// time since the previous update, so the bar moves every frame
		const double t = now();
		if (!g_sp.seen || (level > g_sp.level ? level - g_sp.level : g_sp.level - level) > kSnap)
		{
			g_sp.level = g_sp.from = level;
			g_sp.glide_dur = 0.0;
		}
		else
		{
			const double gap = t - g_sp.last_update;
			g_sp.from = g_sp.level;
			g_sp.glide_t0 = t;
			g_sp.glide_dur = gap < 1.0 / 60.0 ? 1.0 / 60.0 : gap > 0.25 ? 0.25 : gap;
		}
		g_sp.target = level;
		g_sp.last_update = t;
		g_sp.seen = true;
		g_sp.ready = charged;

		const auto set_scale = reinterpret_cast<SetScaleFn>(kSetScale);
		const auto set_dims = reinterpret_cast<SetDimsFn>(kSetDims);
		reinterpret_cast<SetTextureFn>(kSetTexture)(fill, nullptr, charged ? kSpFullB : kSpFull);   // plasma next frame
		// SetPos only moves the element now with a non-zero flag (0 = tween target)
		set_scale(fill, nullptr, kFillSX, kFillSY, 0, 0);
		set_dims(fill, nullptr, 64.0f, 256.0f, 0);
		sp_frame();   // window, texture, cap and glow right away
		if (!g_tube_logged)
		{
			g_tube_logged = true;
			gameplay_marker("first star power update");
			log("star power fill: smooth fill active (level %.2f, %s)", level, charged ? "charged" : "charging");
		}
	}

	// 1.46: a multiplayer tube (tools/wor_mp.py sp_desc): the DE's segments in a zero-size window (z kMpSrcZ) carry
	// the level, (default.x, default.y x fill) per segment; the tube's own fill (z kMpFillZ) sits in the clip window
	// beside it. Read every frame; the engine runs when the level or the charged state changes.
	int g_mp_tube_logs = 0;

	void mp_tube_source(void *src)
	{
		g_mp_seen = now();
		void *parent = *reinterpret_cast<void **>(field(src, kElementParent));
		if (!parent)
			return;
		void *clip = nullptr, *fill = nullptr;
		for (void *e = *reinterpret_cast<void **>(field(parent, kElementFirstChild)); e && !clip;
		     e = *reinterpret_cast<void **>(field(e, kElementNextSibling)))
		{
			void *c = *reinterpret_cast<void **>(field(e, kElementFirstChild));
			if (e != src && c && fabsf(f32(c, kElementZ) - kMpFillZ) < 1e-4f)
				clip = e, fill = c;
		}
		if (!clip)
			return;
		float sum = 0.0f;
		int n = 0;
		bool charged = false;
		for (void *s = *reinterpret_cast<void **>(field(src, kElementFirstChild)); s;
		     s = *reinterpret_cast<void **>(field(s, kElementNextSibling)))
		{
			const float sx = f32(s, kElementScale), sy = f32(s, kElementScale + 4);
			float f = sx > 1e-4f ? sy / sx : 0.0f;
			sum += f < 0.0f ? 0.0f : f > 1.0f ? 1.0f : f;
			++n;
			const uint32_t t = texture_of(s);
			charged = charged || t == kSpFill[1][0] || t == kSpFill[1][1];
		}
		if (n == 0)
			return;
		const float level = sum / n;
		StarPower *s = tube_for(clip);
		if (s->clip == clip && s->seen && fabsf(level - s->target) < 1e-4f && charged == s->ready)
			return;
		tube_set(clip, fill, level, charged);
		if (g_mp_tube_logs < 6)
		{
			++g_mp_tube_logs;
			log("star power: multiplayer tube %p level %.2f (%d segments), %s", clip, level, n, charged ? "charged" : "charging");
		}
	}
