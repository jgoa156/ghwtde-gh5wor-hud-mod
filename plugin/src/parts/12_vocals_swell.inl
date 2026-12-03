// vocals: the fill pool and the swell.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	// a pool sprite laid over [x, x + w] (the sprite is 1 wide, just -1 in x), centred on ym, h tall (the desc's kPaintH)
	void pool_place(void *e, float x, float ym, float w, float h)
	{
		const float sy = h / kPaintH;
		reinterpret_cast<SetPosFn>(kSetPos)(e, nullptr, x, ym, 1);
		reinterpret_cast<SetScaleFn>(kSetScale)(e, nullptr, w, sy, 0, 0);
		f32(e, kElementPosTarget) = x, f32(e, kElementPosTarget + 4) = ym;
		f32(e, kElementScaleTarget) = w, f32(e, kElementScaleTarget + 4) = sy;
	}

	// 2.16 (polish 4.9, approved as mocked: mock_polish_v1.fill_swell): WoR's sung fill glows by its distance d behind the
	// now line: FWHM kVSwellFwAt[0] (the bar included) to kVSwellD[0], easing to kVSwellFwAt[1] by kVSwellD[1], none past
	// it. 2.08-2.15's trail was keyed to the stretch's own end and gone 0.25 s after it stopped growing; the swell follows
	// the position. Pieces on a fixed grid behind the line (kVSwellStep apart, each a tent kVSwellStep either side: the
	// tents sum to 1): each piece of each fill drawn this frame gets a pool sprite at its tent (first come; the pool is
	// shared), alpha = the fill's share of the tent x the fill's alpha (a fill's end fades over ~a step), texture = the
	// profile for the piece's FWHM (tools/wor_vocals.py _swell_tex: the glow minus the fill's own light, Add)
	struct SwellPiece { float x, ym, h, a, fw; bool sp; };
	SwellPiece g_swell[kVSwellPool] = {};
	int g_swell_n = 0;
	double g_swell_t = -1.0;
	void *g_swell_sprite[kVSwellPool] = {};

	float swell_fw(float d)
	{
		float t = (d - kVSwellD[0]) / (kVSwellD[1] - kVSwellD[0]);
		t = t < 0.0f ? 0.0f : (t > 1.0f ? 1.0f : t);
		return kVSwellFwAt[0] + (kVSwellFwAt[1] - kVSwellFwAt[0]) * t;
	}

	// once a frame, at the first swell sprite's update (the fills, earlier children of the root, have updated)
	void vocal_swell_tick()
	{
		const double t = now();
		if (t - g_swell_t < 0.004)
			return;
		g_swell_t = t;
		g_swell_n = 0;
		const int nk = static_cast<int>(kVSwellD[1] / kVSwellStep + 0.5f) + 1;
		auto prim = [](float u) { return u - 0.5f * u * fabsf(u); };   // integral of the tent 1 - |u|
		for (int i = 0; i < kFills; ++i)
		{
			const FillDrawn &d = g_fill_drawn[i];
			if (t - d.t > 0.05 || d.x1 <= d.x0 || d.a <= 0.0f)
				continue;
			for (int k = 0; k < nk; ++k)
			{
				const float xc = g_now_x - k * kVSwellStep;
				float u0 = (d.x0 - xc) / kVSwellStep, u1 = (d.x1 - xc) / kVSwellStep;
				u0 = u0 < -1.0f ? -1.0f : u0;
				u1 = u1 > 1.0f ? 1.0f : u1;
				const float share = u1 > u0 ? prim(u1) - prim(u0) : 0.0f;
				if (share < 0.004f)
					continue;
				if (g_swell_n >= kVSwellPool)
				{
					static int full_logs = 0;
					if (full_logs++ < 3)
						log("vocals: swell pool full (%d pieces)", kVSwellPool);
					return;
				}
				g_swell[g_swell_n++] = { xc - kVSwellStep, 0.5f * (d.y0 + d.y1), d.y1 - d.y0, share * d.a,
				                         swell_fw(k * kVSwellStep), d.sp };
			}
		}
	}

	void vocal_swell(void *e)
	{
		if (!kVSwellOn)   // 2026-12-02 (user: "too much blur on hitting notes", mock_vocal_blur_v1 A): the fill's own glow only
		{
			set_alpha(e, 0.0f);
			return;
		}
		int slot = -1;
		for (int i = 0; i < kVSwellPool && slot < 0; ++i)
			if (g_swell_sprite[i] == e)
				slot = i;
		for (int i = 0; i < kVSwellPool && slot < 0; ++i)
			if (!g_swell_sprite[i])
				g_swell_sprite[i] = e, slot = i;
		vocal_swell_tick();
		if (slot < 0 || slot >= g_swell_n)
		{
			set_alpha(e, 0.0f);
			return;
		}
		const SwellPiece &p = g_swell[slot];
		constexpr int nt = sizeof(kVSwellTex) / sizeof(kVSwellTex[0]);
		int j = static_cast<int>((p.fw - kVSwellFw0) / kVSwellFwQ + 0.5f);
		j = j < 0 ? 0 : (j >= nt ? nt - 1 : j);
		set_texture_keep_dims(e, kVSwellTex[j]);
		pool_place(e, p.x, p.ym, 2.0f * kVSwellStep, p.h + 2.0f * kVSwellPad);
		reinterpret_cast<SetRgbaFn>(kSetRgba)(e, nullptr, p.sp ? kPaintSpRgba : kPaintRgba, 1);
		set_alpha(e, p.a);
		static bool logged = false;
		if (!logged && p.a > 0.5f)
			logged = true, log("vocals: swell piece at x %.1f (d %.1f) fwhm %.1f alpha %.2f", p.x, g_now_x - p.x - kVSwellStep, p.fw, p.a);
	}

	// 2.16 (polish 4.10, approved as mocked: mock_polish_v1.sp_fill_outline): WoR keeps the yellow outline round a star
	// power fill: a kVRingW ring inside fill slot i's box (the desc's colour, wor_vocals.RING_RGB): k 0 the top / bottom
	// bars along the stretch, 1 / 2 the left / right ends, an end only where the stretch meets the note's own wall
	void *g_ring_sprite[3][kFills] = {};
