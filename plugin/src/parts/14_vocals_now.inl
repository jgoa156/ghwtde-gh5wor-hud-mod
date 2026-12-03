// vocals: the now line, note tests, star power strip and bolt.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	void vocal_now(void *e, uint32_t tex)
	{
		g_wor_vh_t = now();
		constexpr int frames = sizeof(kVNow[0]) / sizeof(kVNow[0][0]);
		static const int order[8] = { 0, 5, 2, 7, 4, 1, 6, 3 };
		const int tick = static_cast<int>(now() * 60.0);
		const uint32_t want = kVNow[vocal_sp() ? 1 : 0][frames == 8 ? order[tick % 8] : tick % frames];
		if (want != tex)
			set_texture_keep_dims(e, want);
	}

	bool is_vocal_now(uint32_t tex)
	{
		for (const auto &family : kVNow)
			for (uint32_t t : family)
				if (t == tex)
					return true;
		return false;
	}

	bool is_vocal_note(uint32_t tex)
	{
		for (uint32_t t : kVNote)
			if (t == tex)
				return true;
		return false;
	}

	// 1.63 diagnostics (user 2026-10-27: the vocalist's star power strip never fills, single or band): every distinct
	// scale / alpha / dims a strip segment gets, up to 24, so the log says whether the DE writes them at all
	float g_vsp_seen[24][3] = {};
	int g_vsp_n = 0;

	// 2.00 (user 2026-11-10: the vocal strip "lacks the lightning when charged ... the same as in the other star power
	// tubes except it's horizontal"; WoR keeps it through the whole drain): each segment's bolt sprite (tools/wor_vocals.py
	// SP_BOLT_*) covers its fill (same scale) while the strip is charged: >= 50 %, or star power on and not empty, like
	// tube_set's charged look. The strip's level is the three segments' (each found by its container's x), as of the
	// latest frame.
	float g_vsp_level[3] = {};
	int g_vsp_bolt_logs = 0;

	void vocal_sp_bolt(void *bolt, void *seg, float level)
	{
		int i = static_cast<int>(floorf((f32(seg, kElementPos) - kVSpSegX0) / kVSpSegLen + 0.5f));
		i = i < 0 ? 0 : i > 2 ? 2 : i;
		g_vsp_level[i] = level;
		const float total = (g_vsp_level[0] + g_vsp_level[1] + g_vsp_level[2]) / 3.0f;
		const bool charged = total >= 0.499f || (vocal_sp() && total > 0.01f);
		const bool show = charged && level > 0.01f;
		set_alpha(bolt, show ? 1.0f : 0.0f);
		if (!show)
			return;
		if (fabsf(f32(bolt, kElementScale + 4) - level) > 1e-3f || fabsf(f32(bolt, kElementScale) - 1.0f) > 1e-3f)
			reinterpret_cast<SetScaleFn>(kSetScale)(bolt, nullptr, 1.0f, level, 0, 0);
		const int n = static_cast<int>(sizeof(kVSpBolt) / sizeof(kVSpBolt[0]));
		// each segment a different frame, so the three bolts don't flicker in step
		const uint32_t want = kVSpBolt[(static_cast<long long>(now() * kVSpBoltFps) + 3 * i) % n];
		if (texture_of(bolt) != want)
			set_texture(bolt, want);
		if (g_vsp_bolt_logs < 3)
			++g_vsp_bolt_logs, log("vocal sp: charged lightning on segment %d (strip %.2f, star power %d)", i, total, vocal_sp() ? 1 : 0);
	}

	void vocal_sp_segment(void *e)
	{
		// 1.86: the fill follows its level source (glow<i>_src, the sibling the DE's widget scales: fill = scale y / x)
		// 1.89: the segment's white tip (texture kVSpTip, a sibling) sits at the fill's end while it fills
		void *parent = *reinterpret_cast<void **>(field(e, kElementParent));
		void *tip = nullptr, *bolt = nullptr;
		float level = -1.0f;
		for (void *s = parent ? *reinterpret_cast<void **>(field(parent, kElementFirstChild)) : nullptr; s;
		     s = *reinterpret_cast<void **>(field(s, kElementNextSibling)))
		{
			if (s == e)
				continue;
			if (texture_of(s) == kVSpTip)
			{
				tip = s;
				continue;
			}
			if (fabsf(f32(s, kElementZ) - kVSpBoltZ) < 1e-5f)
			{
				bolt = s;
				continue;
			}
			if (level >= 0.0f)
				continue;
			const float ssx = f32(s, kElementScale), ssy = f32(s, kElementScale + 4);
			float f = ssx > 1e-4f ? ssy / ssx : 0.0f;
			f = f < 0.0f ? 0.0f : f > 1.0f ? 1.0f : f;
			if (fabsf(f32(e, kElementScale + 4) - f) > 1e-3f || fabsf(f32(e, kElementScale) - 1.0f) > 1e-3f)
				reinterpret_cast<SetScaleFn>(kSetScale)(e, nullptr, 1.0f, f, 0, 0);
			level = f;
		}
		if (tip && level >= 0.0f)
		{
			const bool show = level > 0.02f && level < 0.98f;
			set_alpha(tip, show ? 1.0f : 0.0f);
			if (show)
			{
				const float y = f32(e, kElementPos + 4) + f32(e, kElementDims + 4) * level;
				if (fabsf(f32(tip, kElementPos + 4) - y) > 0.01f)
					reinterpret_cast<SetPosFn>(kSetPos)(tip, nullptr, f32(e, kElementPos), y, 1);
			}
		}
		if (bolt && level >= 0.0f && parent)
			vocal_sp_bolt(bolt, parent, level);
		const float sx = f32(e, kElementScale), sy = f32(e, kElementScale + 4), a = f32(e, kElementAlpha);
		for (int i = 0; i < g_vsp_n; ++i)
			if (fabsf(g_vsp_seen[i][0] - sx) < 0.01f && fabsf(g_vsp_seen[i][1] - sy) < 0.01f && fabsf(g_vsp_seen[i][2] - a) < 0.01f)
				return;
		if (g_vsp_n >= 24)
			return;
		g_vsp_seen[g_vsp_n][0] = sx;
		g_vsp_seen[g_vsp_n][1] = sy;
		g_vsp_seen[g_vsp_n][2] = a;
		++g_vsp_n;
		log("vocal sp segment %p: scale %.3f x %.3f, alpha %.2f, dims %.1f x %.1f, rot %.1f deg, parent rot %.1f deg", e, sx, sy, a,
		    f32(e, kElementDims), f32(e, kElementDims + 4), f32(e, kElementRot) * 57.2957795f,
		    f32(*reinterpret_cast<void **>(field(e, kElementParent)), kElementRot) * 57.2957795f);
	}
