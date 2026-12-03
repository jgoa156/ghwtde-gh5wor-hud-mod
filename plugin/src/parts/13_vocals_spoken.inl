// vocals: rings, spoken notes, phrase markers.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	void vocal_ring(void *e, int k)
	{
		int slot = -1;
		for (int i = 0; i < kFills && slot < 0; ++i)
			if (g_ring_sprite[k][i] == e)
				slot = i;
		for (int i = 0; i < kFills && slot < 0; ++i)
			if (!g_ring_sprite[k][i])
				g_ring_sprite[k][i] = e, slot = i;
		const FillDrawn *d = slot >= 0 ? &g_fill_drawn[slot] : nullptr;
		if (!d || now() - d->t > 0.05 || !d->sp || d->x1 <= d->x0 || (k == 1 && !d->at_l) || (k == 2 && !d->at_r))
		{
			set_alpha(e, 0.0f);
			return;
		}
		const float ym = 0.5f * (d->y0 + d->y1), h = d->y1 - d->y0;
		if (k == 0)
			pool_place(e, d->x0, ym, d->x1 - d->x0, h);
		else
			pool_place(e, k == 1 ? d->x0 : d->x1 - kVRingW, ym, kVRingW, h);
		set_alpha(e, d->a);
		static bool logged = false;
		if (!logged)
			logged = true, log("vocals: star power fill ring over %.1f..%.1f", d->x0, d->x1);
	}
	// 2.01 spoken notes (user 2026-11-10: mock_spoken_wor_v1 approved, "spaced trapezoids for each word just like WOR"):
	// the DE's spoken sprites carry our blank kVSpkSrc (theme field a53e0834), so they draw nothing and we find them
	// here. Each word gets a WoR bump on the bottom line from the pool (kVSpk: left cap, middle, right cap, fill; root
	// children, tools/wor_vocals.py SPK_*): flat top from the word's start, kVSpkTopMin wide or the word's length, caps
	// outside it, at least kVSpkGap of line between bumps. A bump that would overlap the one before is pushed right, the
	// push fixed when the word is first seen (so it never jumps back when the word before leaves). The fill grows while
	// the word crosses the now line sung (g_vsung_line), as the part of the word passed, laid over the bump's top.
	struct VSpk
	{
		void *e;
		double t, t0;           // last seen, first seen
		float left, w, lastx;   // the word (root units), its left end last frame
		float push;             // the bump's shift right of its natural place (set once)
		bool pushed, sp;
		float fill;             // 0..1 of the word sung
	};
	VSpk g_vspk[32] = {};
	VSpk *g_vspk_order[kVSpkPool] = {};
	int g_vspk_n = 0;
	double g_vspk_tick = 0.0;
	void *g_spk_sprite[4][kVSpkPool] = {};

	void vocal_spoken_note(void *e)
	{
		float l, w, c;
		if (!note_root(e, l, w, c))
			return;
		void *ns = *reinterpret_cast<void **>(field(e, kElementParent));
		void *win = ns ? *reinterpret_cast<void **>(field(ns, kElementParent)) : nullptr;
		if (win)
		{
			g_win_left = f32(win, kElementPos);
			g_win_right = g_win_left + f32(win, kElementDims) * f32(win, kElementScale);
		}
		const double t = now();
		VSpk *r = nullptr;
		for (VSpk &q : g_vspk)
			if (q.e == e)
				r = &q;
		if (r && (l > r->lastx + 5.0f || t - r->t > 0.3))   // the element now holds another word
			*r = VSpk(), r->e = e, r->t0 = t;
		if (!r)
		{
			for (VSpk &q : g_vspk)
				if (!q.e || t - q.t > 0.3)
				{
					r = &q;
					break;
				}
			if (!r)
				return;
			*r = VSpk(), r->e = e, r->t0 = t;
			static int logs = 0;
			if (logs < 12)
				++logs, log("vocals: spoken note %p left %.1f w %.1f cy %.1f (window %.1f..%.1f)", e, l, w, c, g_win_left, g_win_right);
		}
		r->t = t, r->left = l, r->w = w, r->lastx = l;
	}

	void spk_bump(const VSpk &r, float &b0, float &b1)
	{
		b0 = r.left - kVSpkCap + r.push;
		b1 = b0 + 2.0f * kVSpkCap + (r.w > kVSpkTopMin ? r.w : kVSpkTopMin);
	}

	void vocal_spoken_tick()
	{
		const double t = now();
		if (t - g_vspk_tick < 0.004)
			return;
		g_vspk_tick = t;
		VSpk *live[32];
		int n = 0;
		for (VSpk &q : g_vspk)
			if (q.e && t - q.t < 0.2)
				live[n++] = &q;
		for (int i = 1; i < n; ++i)   // by left end
			for (int j = i; j > 0 && live[j]->left < live[j - 1]->left; --j)
			{
				VSpk *x = live[j];
				live[j] = live[j - 1], live[j - 1] = x;
			}
		for (int i = 0; i < n; ++i)
		{
			VSpk &r = *live[i];
			// run 091900: every word is first seen at its spawn spot (left 993.0 for all five), not yet at its place: the push
			// waits 50 ms (and for the word before), the bump hidden until then (the spawn spot is in the right edge's fade)
			if (!r.pushed && t - r.t0 > 0.05 && (i == 0 || live[i - 1]->pushed))
			{
				r.pushed = true, r.push = 0.0f;
				if (i > 0)
				{
					float p0, p1;
					spk_bump(*live[i - 1], p0, p1);
					const float want = p1 + kVSpkGap - (r.left - kVSpkCap);
					r.push = want > 0.0f ? want : 0.0f;
				}
				static int logs = 0;
				if (logs < 12)
					++logs, log("vocals: spoken bump for %p: word %.1f..%.1f, pushed %.1f", r.e, r.left, r.left + r.w, r.push);
			}
			if (g_vsung_line && r.w > 0.5f && g_now_x >= r.left && g_now_x <= r.left + r.w)
			{
				const float prog = (g_now_x - r.left) / r.w;
				if (prog > r.fill)
				{
					if (r.fill <= 0.0f)
						r.sp = vocal_sp();
					r.fill = prog;
				}
			}
		}
		g_vspk_n = n < kVSpkPool ? n : kVSpkPool;
		for (int i = 0; i < g_vspk_n; ++i)
			g_vspk_order[i] = live[i];
	}

	void spk_place(void *e, float x, float y, float sx)
	{
		reinterpret_cast<SetPosFn>(kSetPos)(e, nullptr, x, y, 1);
		reinterpret_cast<SetScaleFn>(kSetScale)(e, nullptr, sx, 1.0f, 0, 0);
		f32(e, kElementPosTarget) = x, f32(e, kElementPosTarget + 4) = y;
		f32(e, kElementScaleTarget) = sx, f32(e, kElementScaleTarget + 4) = 1.0f;
	}

	void vocal_spoken_piece(void *e, int k)
	{
		vocal_spoken_tick();
		int slot = -1;
		for (int i = 0; i < kVSpkPool && slot < 0; ++i)
			if (g_spk_sprite[k][i] == e)
				slot = i;
		for (int i = 0; i < kVSpkPool && slot < 0; ++i)
			if (!g_spk_sprite[k][i])
				g_spk_sprite[k][i] = e, slot = i;
		const VSpk *r = slot >= 0 && slot < g_vspk_n ? g_vspk_order[slot] : nullptr;
		float b0 = 0.0f, b1 = 0.0f;
		if (r)
			spk_bump(*r, b0, b1);
		if (!r || !r->pushed || b1 < g_win_left || b0 > g_win_right || (k == 3 && r->fill <= 0.0f))
		{
			set_alpha(e, 0.0f);
			return;
		}
		switch (k)
		{
		case 0:
			spk_place(e, b0 - kVSpkMargin, kVSpkPieceY, 1.0f);
			break;
		case 1:
		{
			const float x0 = b0 - kVSpkMargin + kVSpkCapW - 0.5f, x1 = b1 + kVSpkMargin - kVSpkCapW + 0.5f;
			spk_place(e, x0, kVSpkPieceY, x1 - x0);
			break;
		}
		case 2:
			spk_place(e, b1 + kVSpkMargin - kVSpkCapW, kVSpkPieceY, 1.0f);
			break;
		default:
		{
			const float x0 = b0 + kVSpkCap + kVSpkFillIn, x1 = b1 - kVSpkCap - kVSpkFillIn;   // 2.12: WoR's 3 (was 1.5)
			// 2.03 (run 095611 t189: a pushed bump filled while still right of the line): how much was sung comes from the
			// word's own timing; the bump shows it only as far as the bump itself has crossed the now line
			const float crossed = x1 > x0 ? (g_now_x - x0) / (x1 - x0) : 0.0f;
			float f = r->fill > 1.0f ? 1.0f : r->fill;
			f = crossed < f ? crossed : f;
			const float len = (x1 - x0) * f;
			if (len < 0.5f)
			{
				set_alpha(e, 0.0f);
				return;
			}
			spk_place(e, x0, kVSpkFillY, len);
			reinterpret_cast<SetRgbaFn>(kSetRgba)(e, nullptr, r->sp ? kVSpkSpRgba : kVSpkRgba, 1);
			break;
		}
		}
		set_alpha(e, edge_alpha(0.5f * (b0 + b1)));
	}

	// the now line: green lightning, cyan in star power, a new bolt every 1/60 s (1.89, user 2026-11-04: WoR's animates
	// at least 3x faster than the 1/20 s of 1.58), in a scrambled order so no bolt follows itself
	// 2.12 (mock_vocal_wor_v3 item 8): the phrase-end bars (the DE's vocals_create_phrase_marker: white, 7 wide, rgba
	// 110,110,110,160) dimmer while our vocal highway is up (its now line seen this second). Done here: the 2.12 build's
	// script swap of vocals_create_phrase_marker stopped the game at the song's start (runs 005532 / 005900).
	double g_wor_vh_t = -10.0;

	void vocal_phrase_marker(void *e)
	{
		if (now() - g_wor_vh_t > 1.0 || fabsf(f32(e, kElementDims) - 7.0f) > 0.01f ||
		    *reinterpret_cast<uint32_t *>(field(e, kElementRgbaTarget)) != kPhraseMarkDe)
			return;
		reinterpret_cast<SetRgbaFn>(kSetRgba)(e, nullptr, kPhraseMarkRgba, 1);
		// 2.16 (polish 4.6): WoR's rows (no cap above the top line, a hard start, a short fade at the bottom) from the texture's
		// alpha (tools/wor_vocals.py _pmark_tex); the bar keeps its place and size. Once set, it is no longer white, so it is
		// not seen here again
		set_texture_keep_dims(e, kVPMarkTex);
		static int logs = 0;
		if (logs++ < 2)
			log("vocals: phrase-end bar as WoR's (grey, rows)");
	}
