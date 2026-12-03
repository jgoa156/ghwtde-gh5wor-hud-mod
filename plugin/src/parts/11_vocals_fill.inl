// vocals: note geometry, ultrawide widening, the sung fill.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	void vnote_remember(void *e)
	{
		const double t = now();
		float l = 0.0f, w, c;
		const bool have = note_root(e, l, w, c);
		for (VNoteRec &r : g_vnotes)
			if (r.e == e)
			{
				const float dx = l - r.left;
				const double dt = t - r.t;
				// 1.95 diagnostics (band run 070208: a fill ran 80 units ahead of the now line on a long note; the element
				// 15029C20 was 219.1 then 187.6 wide): is one element laid out more than once per frame, for several notes?
				{
					static int relay_logs = 0;
					if (have && dt < 0.003 && fabsf(dx) > 0.5f && relay_logs < 24)
						++relay_logs, log("vocals: note %p laid again within %.2f ms: left %.1f -> %.1f (w %.1f)", e, dt * 1000.0,
						                  r.left, l, w);
					static int jump_logs = 0;
					if (have && dt >= 0.003 && dt < 0.05 && dx > 5.0f && jump_logs < 24)
						++jump_logs, log("vocals: note %p moved RIGHT %.1f in %.1f ms (left %.1f, w %.1f)", e, dx, dt * 1000.0, l, w);
				}
				if (have && dt > 0.004 && dt < 0.05 && dx < 0.0f && dx > -30.0f)   // a later frame, same note
				{
					const float v = static_cast<float>(dx / dt);
					g_vspeed = now() - g_vspeed_t < 0.2 ? g_vspeed + 0.1f * (v - g_vspeed) : v;
					g_vspeed_t = t;
					static double log_t = 0.0;
					if (g_vspeed_logs < 6 && t - log_t > 5.0)
						++g_vspeed_logs, log_t = t, log("vocals: notes scroll %.1f units/s (frame %.1f ms, %.2f units), drawn %.2f units behind", g_vspeed,
						    dt * 1000.0, dx, -g_vspeed * kVNoteLag);
				}
				r.t = t, r.left = l;
				return;
			}
		VNoteRec &r = g_vnotes[g_vnote_next++ % 128];
		r.e = e;
		r.parent = *reinterpret_cast<void **>(field(e, kElementParent));
		r.t = t, r.left = l;
		if (g_vnote_geo_logs < 6)
		{
			++g_vnote_geo_logs;
			log("vocals: note %p in %p pos %.1f,%.1f dims %.1f x %.1f scale %.2f,%.2f rot %.2f", e, r.parent,
			    f32(e, kElementPos), f32(e, kElementPos + 4), f32(e, kElementDims), f32(e, kElementDims + 4),
			    f32(e, kElementScale), f32(e, kElementScale + 4), f32(e, kElementRot));
		}
	}

	// the note's left end and width (positive), from its live position, signed width and justification (just at
	// 0x1a4/0x1a8: -1 = pos is the left/top edge); cy = its vertical centre.
	// 1.97: a NEGATIVE width does not flip the quad: it still draws to the right of its anchor ([pos, pos + |w|]); the
	// sign only mirrors the texture. 1.92-1.96 took pos for the right end, so every note was placed one width too far
	// left. Proof (band runs 2026-11-08 061311..063410): two notes "sharing a left end" (a 30.4 and a 69.0, both
	// reading 1201.6) got diagnostic bars set at that same left drawn 38.6 apart = 69.0 - 30.4, in the order and gap of
	// the chart; a watch on the 69.0 one showed its pos changing only once a frame, before the element pass; and a note
	// spawns at pos 1280 (the window's right edge): its LEFT end there, scrolling in. The pool sprites draw the same way
	// (the bars set on [pos - w, pos] matched the boxes only because both were one width off): every fill came one width
	// early, the box filled whole as it reached the line (user 2026-11-07), and each sung fill sat ~3 units left of its box
	constexpr size_t kElementJust = 0x1a4;
	void note_span(void *n, float &left, float &w, float *cy = nullptr)
	{
		const float x = f32(n, kElementPos), d = f32(n, kElementDims) * f32(n, kElementScale);
		left = x - (f32(n, kElementJust) + 1.0f) * 0.5f * fabsf(d);
		w = fabsf(d);
		if (cy)
			*cy = f32(n, kElementPos + 4) - f32(n, kElementJust + 4) * 0.5f * f32(n, kElementDims + 4) * f32(n, kElementScale + 4);
	}

	// 1.93 (user 2026-11-06: "you're still not filling the boxes"), everything in the highway ROOT's coordinates:
	// - 1.92 took the engine paint's x (10) for the now line: that is the screen's LEFT EDGE (notes spawn at 1280 = the
	//   right edge), so every fill sat on the sliver of a note leaving the screen. The line is kVNowRootX in the root
	//   (now_bar / pitch_area / WoR_now_line from the desc: 929 px in the 2560x1080 frames, measured 928).
	// - the engine's notes are anchored at note_scale's CENTRE (default pos_anchor): a note at y 22.5 draws at 849.5 px
	//   (measured), = root 48 + 37.5 + 22.5; the top-left reading put it 37.5 units too high
	// - the 1.92 pool sprites in note_scale (created 0 wide) never drew at all (frames of the 1.93 diagnostic run: placed,
	//   opaque, yellow, invisible): the pool is in the root now, 1 wide at creation, like Get Ready and the glows
	// note_scale sits (just -1) in window, window (just -1) in root; positions and scales read live
	bool note_root(void *n, float &left, float &w, float &cy, float *h)
	{
		void *ns = *reinterpret_cast<void **>(field(n, kElementParent));
		void *win = ns ? *reinterpret_cast<void **>(field(ns, kElementParent)) : nullptr;
		if (!win)
			return false;
		float l, ww, c;
		note_span(n, l, ww, &c);
		const float nsx = f32(ns, kElementScale), nsy = f32(ns, kElementScale + 4);
		const float wsx = f32(win, kElementScale), wsy = f32(win, kElementScale + 4);
		// x: no centre offset (1.93 test 4: with note_scale's half width added, the fills began ~15 px into each note and
		// ran 20 px past its end); y: centre-anchored (a note at y 22.5 draws at 849.5 px, measured)
		const float ox = f32(win, kElementPos) + wsx * f32(ns, kElementPos);
		const float oy = f32(win, kElementPos + 4) + wsy * (f32(ns, kElementPos + 4) + nsy * 0.5f * f32(ns, kElementDims + 4));
		left = ox + wsx * nsx * l;
		w = wsx * nsx * ww;
		cy = oy + wsy * nsy * c;
		if (h)
			*h = fabsf(wsy * nsy * f32(n, kElementDims + 4) * f32(n, kElementScale + 4));
		return true;
	}

	// 1.94: the inside of a note's rectangle (between its walls' inner edges, from its band's texture), in the root
	bool note_inside(void *n, float &x0, float &x1, float &y0, float &y1)
	{
		float left, w, cy, h;
		if (!note_root(n, left, w, cy, &h))
			return false;
		const uint32_t tex = texture_of(n);
		constexpr int bands = sizeof(kVNote) / sizeof(kVNote[0]);
		int band = bands / 2;
		for (int i = 0; i < bands; ++i)
			if (kVNote[i] == tex)
				band = i;
		const float top = cy - 0.5f * h;
		// 2.14 (user 2026-12-02: the sung fill "needs to be seemlessly ... no borders, it needs to perfectly blend in"):
		// the outline's whole box (kVNoteOut, measured on the band's texture), so the fill covers the walls entirely;
		// 2.07-2.13 used the 2.05 / 2.07 inside, ~2 units short of the 2.12 outline on every side
		const float *o = kVNoteOut[band];
		x0 = left + o[0] * w, x1 = left + o[1] * w;
		y0 = top + o[2] * h, y1 = top + o[3] * h;
		return true;
	}

	float g_fill_hscale = 1.0f;   // the notes' vertical scale in the root (the fill's height follows it)
	float g_win_left = -1e9f;     // the window's left edge in the root (the notes are clipped there)
	float g_win_right = 1e9f;     // and its right edge
	void *g_vwin = nullptr, *g_vns = nullptr;   // the vocal highway's window and note_scale, from live notes
	double g_vwin_t = 0.0;

	// 1.93 (user 2026-11-07: "any elements outside 1080p range should fade"): the window clips the notes and lyrics at
	// the 16:9 edges (root -290 / 990), well past the highway lines' ends (root kVLineL / kVLineR): from the lines' ends
	// to the clip edges they fade out instead of being sliced
	// 2.13 ultrawide (mock_ultrawide_v1, user "Start the plan" 2026-11-30): on a screen wider than 16:9 the window grows
	// to the screen edges (canvas -ext .. 1280 + ext; the Ultrawide Fix 1.3 draws the vocal highway "wide", so nothing
	// past the 16:9 edges is cut) and its children move back by the same amount, so the notes and lyrics stay where they
	// are and run on past the left 16:9 edge to the screen's. The notes still spawn at the old right edge (note_scale x
	// 1280), so the right fade stays there (g_fade_right) until the spawn is moved; the spawn is logged for that.
	constexpr float kVRootX = 288.0f;   // the desc root's x in the vocal highway (= canvas x)
	float g_fade_right = 1e9f;    // the right fade's end (root x): the window's right edge, or the spawn edge when widened
	void *g_uw_win = nullptr;
	int g_uw_spawn_logs = 0;

	float ultrawide_ext()
	{
		const float w = *reinterpret_cast<const float *>(0xd5ab60), h = *reinterpret_cast<const float *>(0xd5ab64);
		if (!(w > 0.0f) || !(h > 0.0f) || w / h <= 16.0f / 9.0f + 0.01f)
			return 0.0f;
		return 0.5f * (1280.0f * (w / h) / (16.0f / 9.0f) - 1280.0f);   // canvas units past each 16:9 edge
	}

	// 2.13 ultrawide spawn (mock_ultrawide_v1: notes and lyrics run to the screen edges). The engine's scrolling vocal
	// highway (vtable 0xa11ba0, built at each song start: exe 0x46b160) keeps T = vocal_scrolling_highway_timespan / the
	// song's vocals_scroll_speed; every frame the speed is 865.0 (the double at 0xa11bd8, its only reader 0x46b3e3) / T
	// units a ms, and notes and lyrics are taken in up to now + T ahead (0x46f7a0, 0x470540): so they enter 865 units
	// past the now line, the 16:9 right edge. Both times f keeps the speed and moves the entry 865 (f - 1) right: f puts
	// it just past the screen's right edge. Set once, when the screen size is known, before any song builds its highway
	// (boot); 16:9 and narrower: untouched.
	constexpr uint32_t kVocalTimespan = 0x969d9dd7;   // vocal_scrolling_highway_timespan (vocals_highway.qb, 3000)
	constexpr uintptr_t kVocalSpanUnits = 0xa11bd8;   // double 865.0
	bool g_uw_spawn_done = false, g_uw_spawn = false;

	// and on the left: the same update (exe 0x46e170, per element of note_scale) destroys a note once its right end
	// passes note_scale x 0 (0x46e621: comisd xmm1, xmm2(0); jb destroy) and a lyric once its right end passes 160 or 0
	// (0x46e73d: comisd xmm2, xmm0; the movss between; jb destroy): the 16:9 left edge, the words a bit before it (they
	// vanished near canvas 160 in the 11-30 frames). Both compares are moved to stubs that compare with ours: notes with
	// g_uw_kill_note (0 = the engine's), lyrics with min(the engine's 160 / 0, g_uw_kill_lyric) (1e30 = the engine's).
	// uw_kill_update sets them to the screen's left edge in note_scale units (its x 0 is canvas 1, unchanged by
	// uw_widen) only while our widened vocal window is live; with any other HUD theme the engine's edges stay.
	double g_uw_kill_note = 0.0, g_uw_kill_lyric = 1e30, g_uw_kill_x = 0.0;
	bool uw_kill_patch(uintptr_t site, const uint8_t *orig, size_t len, const uint8_t *stub, size_t stub_len, size_t disp_at,
	                   const double *var, uintptr_t kill, const char *what)
	{
		if (memcmp(reinterpret_cast<const void *>(site), orig, len) != 0)
		{
			log("ultrawide: %s left edge not moved (unexpected bytes at %08x)", what, static_cast<unsigned>(site));
			return false;
		}
		uint8_t *s = static_cast<uint8_t *>(VirtualAlloc(nullptr, 64, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE));
		if (!s)
			return false;
		size_t n = stub_len;
		memcpy(s, stub, stub_len);                                    // the site's work, comparing with *var
		*reinterpret_cast<uint32_t *>(s + disp_at) = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(var));
		s[n++] = 0x0F, s[n++] = 0x82;                                 // jb destroy
		*reinterpret_cast<int32_t *>(s + n) = static_cast<int32_t>(kill - (reinterpret_cast<uintptr_t>(s) + n + 4)), n += 4;
		s[n++] = 0xE9;                                                // jmp back after the site
		*reinterpret_cast<int32_t *>(s + n) = static_cast<int32_t>((site + len) - (reinterpret_cast<uintptr_t>(s) + n + 4)), n += 4;
		DWORD old = 0;
		if (!VirtualProtect(reinterpret_cast<void *>(site), len, PAGE_EXECUTE_READWRITE, &old))
			return false;
		uint8_t *p = reinterpret_cast<uint8_t *>(site);
		p[0] = 0xE9;
		*reinterpret_cast<int32_t *>(p + 1) = static_cast<int32_t>(reinterpret_cast<uintptr_t>(s) - (site + 5));
		for (size_t i = 5; i < len; ++i)
			p[i] = 0x90;
		VirtualProtect(p, len, old, &old);
		FlushInstructionCache(GetCurrentProcess(), p, len);
		return true;
	}

	void uw_spawn_try()
	{
		const float w = *reinterpret_cast<const float *>(0xd5ab60), h = *reinterpret_cast<const float *>(0xd5ab64);
		if (!(w > 0.0f) || !(h > 0.0f))
			return;                                       // the screen size isn't known yet
		g_uw_spawn_done = true;
		const float ext = ultrawide_ext();
		if (ext <= 0.0f)
			return;
		uint8_t *g = find_symbol(kVocalTimespan);
		double *units = reinterpret_cast<double *>(kVocalSpanUnits);
		const int32_t t = g ? *reinterpret_cast<int32_t *>(g + 0xc) : 0;
		if (!g || t < 500 || t > 20000 || *units != 865.0)
		{
			log("ultrawide: vocal spawn not moved (timespan symbol %p value %d, units %.1f)", g, t, *units);
			return;
		}
		const double f = 1.0 + (ext + 1.0) / 865.0;
		DWORD old;
		if (!VirtualProtect(units, sizeof(double), PAGE_READWRITE, &old))
			return;
		*units = 865.0 * f;
		VirtualProtect(units, sizeof(double), old, &old);
		*reinterpret_cast<int32_t *>(g + 0xc) = static_cast<int32_t>(t * f + 0.5);
		// (2026-12-02 run 001532: with only the two above, nothing entered past the 16:9 edge and the notes ran 25% slow)
		// the notes' and lyrics' x is nowx + (W - nowx) (t - now) / T (exe 0x46e5ab, W the double 1280 at 0xa11c40,
		// loaded once per element at 0x46e561, a constant other code shares) and a new one is placed at the float 1280
		// at 0xa11b88 (0x46cec4): both loads repointed to W' = 1280 + 865 (f - 1), so they enter at W' at the same
		// speed (W' - 415) / (T f) = 865 / T, and the pitch wave (865 f / T f) keeps pace
		static double w_d;
		static float w_f;
		w_d = 1280.0 + 865.0 * (f - 1.0);
		w_f = static_cast<float>(w_d);
		const auto repoint = [](uintptr_t disp, uint32_t was, const void *now_) {
			if (*reinterpret_cast<const uint32_t *>(disp) != was)
				return false;
			DWORD o = 0;
			if (!VirtualProtect(reinterpret_cast<void *>(disp), 4, PAGE_EXECUTE_READWRITE, &o))
				return false;
			*reinterpret_cast<uint32_t *>(disp) = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(now_));
			VirtualProtect(reinterpret_cast<void *>(disp), 4, o, &o);
			FlushInstructionCache(GetCurrentProcess(), reinterpret_cast<void *>(disp), 4);
			return true;
		};
		const bool w1 = repoint(0x46e565, 0xa11c40, &w_d), w2 = repoint(0x46cec6, 0xa11b88, &w_f);
		log("ultrawide: vocal highway width 1280 -> %.1f (update %s, new elements %s)", w_d, w1 ? "ok" : "NOT patched",
		    w2 ? "ok" : "NOT patched");
		// 2.15 (run 023418, 2026-12-02: lyrics ~270 units apart and later and later, words of two phrases on top of each
		// other at the song's end, a phrase's notes missing; every note 20% short: the song's first notes 49.6 / 19.2 /
		// 29.5 / 219.1 wide at 2.12, 38.1 / 15.4 / 22.1 / 174.0 in every 2.13+ ultrawide run): the highway's other two
		// readers of W were left at 1280. Its vtable[5] (0x46ad00: the x a new note or lyric enters at) still said 1280,
		// so the lyric spawn (0x46e9a0) saw each new word 214 units left of where it is drawn, over the previous word,
		// and pushed it right by that much (offset +0xc, kept for good); its vtable[6] (0x46e950: W - the now line's x)
		// still said 865, so durations became 865 / T' units a ms (vtable[8], 0x46ac80: note lengths, the links). The
		// update's start (0x46e426: now x = W - vtable[6]) reads W too: repointed with vtable[6] or neither. Also the
		// x when T is 0 (0x46e559) and the links' start x (0x46f1d4). Checked all first, so it's all of them or none
		{
			struct Site { uintptr_t disp; uint32_t was; const void *now_; };
			const Site sites[] = {
				{ 0x46ad02, 0xa11b88, &w_f },   // vtable[5]: a new element's x
				{ 0x46e55d, 0xa11b88, &w_f },   // the update: x when the timespan is 0
				{ 0x46f1d8, 0xa11b88, &w_f },   // 0x46f080: the links' start x
				{ 0x46e986, 0xa11c40, &w_d },   // vtable[6]: W - the now line's x (durations -> units)
				{ 0x46e428, 0xa11c40, &w_d },   // the update's start: the now line's x = W - vtable[6]
			};
			bool all = true;
			for (const Site &s : sites)
				all = all && *reinterpret_cast<const uint32_t *>(s.disp) == s.was;
			int n = 0;
			if (all)
				for (const Site &s : sites)
					n += repoint(s.disp, s.was, s.now_) ? 1 : 0;
			log("ultrawide: vocal highway's other W readers (spawn x, durations, now line) %s (%d of 5)",
			    all && n == 5 ? "repointed" : "NOT repointed", n);
		}
		g_uw_spawn = true;
		log("ultrawide: vocal spawn moved %.1f units right (x%.4f: timespan %d -> %d ms, units 865 -> %.1f, same speed)",
		    865.0 * (f - 1.0), f, t, *reinterpret_cast<int32_t *>(g + 0xc), *units);
		g_uw_kill_x = -(ext + 2.0);
		static const uint8_t note_orig[] = { 0x66, 0x0F, 0x2F, 0xCA, 0x0F, 0x82, 0xB1, 0x02, 0x00, 0x00 };
		static const uint8_t lyric_orig[] = { 0x66, 0x0F, 0x2F, 0xD0, 0xF3, 0x0F, 0x11, 0x4C, 0x24, 0x38,
		                                      0x0F, 0x82, 0x83, 0x01, 0x00, 0x00 };
		static const uint8_t note_stub[] = { 0x66, 0x0F, 0x2F, 0x0D, 0, 0, 0, 0 };                  // comisd xmm1, [var]
		static const uint8_t lyric_stub[] = { 0xF3, 0x0F, 0x11, 0x4C, 0x24, 0x38,                    // movss [esp+0x38], xmm1
		                                      0xF2, 0x0F, 0x5D, 0x05, 0, 0, 0, 0,                    // minsd xmm0, [var]
		                                      0x66, 0x0F, 0x2F, 0xD0 };                              // comisd xmm2, xmm0
		const bool a = uw_kill_patch(0x46e621, note_orig, sizeof(note_orig), note_stub, sizeof(note_stub), 4, &g_uw_kill_note,
		                             0x46e8dc, "notes");
		const bool b = uw_kill_patch(0x46e73d, lyric_orig, sizeof(lyric_orig), lyric_stub, sizeof(lyric_stub), 10,
		                             &g_uw_kill_lyric, 0x46e8d0, "lyrics");
		log("ultrawide: vocal notes %s, lyrics %s, until note_scale x %.1f (the screen's left edge) with the WoR vocals",
		    a ? "kept" : "NOT kept", b ? "kept" : "NOT kept", g_uw_kill_x);
	}

	void uw_widen(void *win)
	{
		const float ext = ultrawide_ext();
		const float sx = f32(win, kElementScale);
		const float left = f32(win, kElementPos), width = f32(win, kElementDims) * sx;
		if (ext <= 0.0f || !(sx > 0.0f))
		{
			g_fade_right = left + width;
			return;
		}
		if (win == g_uw_win && width > 1290.0f)
			return;
		if (width > 1290.0f)
		{
			g_uw_win = win;                                  // already widened (the same element after a restart)
			return;
		}
		// the root sits at canvas kVRootX: the window's left goes to canvas -ext
		const float new_left = -ext - kVRootX, d = left - new_left;
		const float new_w = width + d + (1280.0f + ext - kVRootX) - (left + width);
		// the right fade: at the screen's edge once the spawn is moved there (uw_spawn_try), else at the old right edge
		// where the notes enter
		g_fade_right = g_uw_spawn ? new_left + new_w : left + width;
		reinterpret_cast<SetDimsFn>(kSetDims)(win, nullptr, new_w / sx, f32(win, kElementDims + 4), 0);
		reinterpret_cast<SetPosFn>(kSetPos)(win, nullptr, new_left, f32(win, kElementPos + 4), 1);
		int n = 0;
		for (void *c = *reinterpret_cast<void **>(field(win, kElementFirstChild)); c && n < 32;
		     c = *reinterpret_cast<void **>(field(c, kElementNextSibling)), ++n)
			reinterpret_cast<SetPosFn>(kSetPos)(c, nullptr, f32(c, kElementPos) + d / sx, f32(c, kElementPos + 4), 1);
		g_uw_win = win;
		g_uw_spawn_logs = 0;
		log("ultrawide: vocal window %.1f..%.1f -> %.1f..%.1f (root x, ext %.1f canvas units), %d children moved %.1f",
		    left, left + width, new_left, new_left + new_w, ext, n, d / sx);
	}

	float edge_alpha(float x)
	{
		const float right = g_fade_right < g_win_right ? g_fade_right : g_win_right;
		const float dl = kVLineL - g_win_left, dr = right - kVLineR;
		const float al = dl > 1.0f ? (x - g_win_left) / dl : 1.0f;
		const float ar = dr > 1.0f ? (right - x) / dr : 1.0f;
		const float a = al < ar ? al : ar;
		return a < 0.0f ? 0.0f : a > 1.0f ? 1.0f : a;
	}

	// the engine's paint: hidden; the newest segment's alpha is the hit state
	void vocal_paint(void *e)
	{
		set_alpha(e, 0.0f);
		void *box = *reinterpret_cast<void **>(field(e, kElementParent));
		if (!box)
			return;
		g_vscale = *reinterpret_cast<void **>(field(box, kElementParent));
		if (g_vscale)
		{
			g_now_x = kVNowRootX;
			void *win = *reinterpret_cast<void **>(field(g_vscale, kElementParent));
			if (win)
			{
				g_fill_hscale = f32(win, kElementScale + 4) * f32(g_vscale, kElementScale + 4);
				g_win_left = f32(win, kElementPos);
			}
			static bool logged = false;
			if (!logged)
			{
				logged = true;
				log("vocals: now line at root x %.1f; note_scale %p (pos %.1f,%.1f dims %.1f x %.1f scale %.3f,%.3f) in window %p "
				    "(pos %.1f,%.1f scale %.3f,%.3f)", g_now_x, g_vscale, f32(g_vscale, kElementPos), f32(g_vscale, kElementPos + 4),
				    f32(g_vscale, kElementDims), f32(g_vscale, kElementDims + 4), f32(g_vscale, kElementScale),
				    f32(g_vscale, kElementScale + 4), win, win ? f32(win, kElementPos) : 0.0f, win ? f32(win, kElementPos + 4) : 0.0f,
				    win ? f32(win, kElementScale) : 0.0f, win ? f32(win, kElementScale + 4) : 0.0f);
			}
		}
		bool seen = false;
		for (void *p : g_vpaint_seen)
			seen = seen || p == e;
		if (!seen)
		{
			g_vpaint_seen[g_vpaint_next++ % 64] = e;
			const uint32_t rgba = *reinterpret_cast<uint32_t *>(field(e, kElementRgbaTarget));
			g_vhit = (rgba >> 24) != 0;
		}
		g_vhit_seen = now();
	}


	// once per frame: extend (or start) the hit stretch of the note at the now line, free stretches of notes gone
	void vocal_fill_tick()
	{
		const double t = now();
		if (t - g_vtick < 0.004)
			return;
		g_vtick = t;
		// 1.95 diagnostics (band run 070955: fills drawn on notes right of the line, or across a gap into the next note;
		// the sprites hold what we set): once a second, every live note element (drawn left, width, centre y, raw pos x,
		// dims x, scale x, slide) and every fill, to match box by box against the frames
		{
			static double dump_t = 0.0;
			static int dumps = 0;
			if (dumps < 40 && t - dump_t > 1.0 && g_vscale)
			{
				++dumps, dump_t = t;
				log("vocals: dump %d t %.3f speed %.1f", dumps, t, g_vspeed);
				for (const VNoteRec &r : g_vnotes)
				{
					float l, ww, c;
					if (!r.e || t - r.t > 0.1 || !note_root(r.e, l, ww, c) || l > 1000.0f || l + ww < -300.0f)
						continue;
					log("vocals:  note %p l %.1f w %.1f cy %.1f%s", r.e, l, ww, c, is_slide(r.e) ? " slide" : "");
				}
				for (int i = 0; i < kFills; ++i)
					if (g_fills[i].note)
						log("vocals:  fill %d on %p u %.1f..%.1f", i, g_fills[i].note, g_fills[i].u0, g_fills[i].u1);
			}
		}
		for (VFill &f : g_fills)
		{
			if (!f.note)
				continue;
			bool live = false;
			for (const VNoteRec &r : g_vnotes)
				live = live || (r.e == f.note && t - r.t < 0.3);
			float nl, nw, nc;
			if (live && note_root(f.note, nl, nw, nc))
			{
				if (nl > f.lastx + 5.0f)   // the element now holds a new note (1.93 test 3: an old fill on an unsung note)
					live = false;
				f.lastx = nl;
			}
			if (!live)
			{
				static int end_logs = 0;
				if (end_logs < 40)
					++end_logs, log("vocals: fill ends on note %p, stretch %.1f..%.1f (t %.3f)", f.note, f.u0, f.u1, t);
				f = VFill();
			}
		}
		// on pitch now: the vocal player's phrase counters (hits [+c808] count each tick sung on pitch, ticks [+c80c] every
		// tick; both zeroed at a phrase's end). 1.93 test 4: the engine paint's hit flag split a perfectly sung 219-unit note
		// into 3 pieces (50.8..84.5, 144.4..147.8, 182.2..215.1)
		{
			static uint32_t last_hits = 0, last_ticks = 0;
			static double hit_t = 0.0, miss_t = 0.0;
			uint32_t hits = 0, ticks = 0;
			g_vsung_line = false;
			if (!vocal_counts(hits, ticks))
				return;
			if (hits < last_hits || ticks < last_ticks)
				last_hits = last_ticks = 0;
			if (hits > last_hits)
				hit_t = t;
			else if (ticks > last_ticks)
				miss_t = t;
			last_hits = hits, last_ticks = ticks;
			// 1.97 (band run 064243, LONG log): the engine scores a note ~370 ms before it reaches our line (fills began
			// 368..381 ms after the engine's note start, for every note; at the 0.32 units/ms scroll that is ~118 units: the
			// engine's "now" sits near root 236). Read live, the counters filled each note one lead early and cut it where the
			// engine's note (or phrase) ended: a perfectly sung 219.1 note stopped at 134.6 when the phrase counters reset.
			// The on-pitch state is kept per frame and read one lead back, so the note at the line shows how ITS moment was sung
			static struct { double t; bool sung; } hist[256] = {};
			static int hist_next = 0;
			hist[hist_next++ % 256] = { t, !(t - hit_t > 0.06 || miss_t > hit_t) };
			const float speed = fabsf(g_vspeed);
			// 2.19: with the highway's clock moved to the scoring's (vhw_time_hook) the state is read live; without it
			// (hook not installed), one 1.97 lead back as before
			const double lead = vocal_clock_live() ? 0.0 : speed > 100.0f && speed < 2000.0f ? kVEngineLead / speed : 0.37;
			bool sung = false, found = false;
			for (int k = 1; k <= 256 && !found; ++k)
			{
				const auto &s = hist[(hist_next - k + 512) % 256];
				if (s.t > 0.0 && s.t <= t - lead)
					found = true, sung = s.sung;
			}
			g_vsung_line = sung;
			if (!sung || !g_vscale)
				return;
		}
		// the note crossing the now line. Band run 065517 (each set of elements spanning the line logged): often two do, and
		// the fill jumped to the one that came second, leaving a sung note half filled (e.g. a 107-unit note cut where a 30-unit
		// one began); the note already being filled keeps it while it is sung. Also skipped: slides (the slanted links: a flat
		// fill would cross the gap; sheared, see is_slide) and anything far wider than a note (a 1024-wide element on the note
		// textures, off screen to the right, took the fill from a sung 265-unit note)
		void *note = nullptr;
		float left = 0.0f, w = 0.0f;
		bool kept = false;
		for (const VNoteRec &r : g_vnotes)
		{
			if (!r.e || r.parent != g_vscale || t - r.t > 0.2 || is_slide(r.e))
				continue;
			float l, ww, c;
			if (!note_root(r.e, l, ww, c) || ww > 600.0f || g_now_x < l || g_now_x > l + ww)
				continue;
			bool filling = false;
			for (const VFill &f : g_fills)
				filling = filling || (f.note == r.e && t - f.last < 0.1);
			// 1.97 (band run 064855): of two unfilled elements across the line, the one the line entered last (smallest u).
			// A recycled element (an old note's, re-laid 180 wide over a sung 187-unit note for a few frames) came first in
			// the list and took the fill at u 26, so the real note's fill began 26 units in instead of snapping to its start
			if (!note || (filling && !kept) || (!kept && !filling && l > left))
				note = r.e, left = l, w = ww, kept = filling;
		}
		if (!note)
			return;
		const float u = g_now_x - left;
		for (VFill &f : g_fills)
			if (f.note == note && t - f.last < 0.1)
			{
				// 1.96 (user 2026-11-07: "the note is filled before it gets past the strike line"; band run 055137 frame t044:
				// a box starting at the line already filled to its end): the end follows the line exactly while sung, never a
				// running maximum (a larger u from earlier kept the fill ahead of the line); the start never passes the end
				{
					static int back_logs = 0;
					if (f.u1 - u > 3.0f && back_logs < 30)
						++back_logs, log("vocals: stretch end pulled back on note %p: %.1f -> %.1f (left %.1f, w %.1f, t %.3f)", note,
						                 f.u1, u, left, w, t);
				}
				f.u1 = u;
				if (f.u0 > u)
					f.u0 = u;
				f.last = t;
				return;
			}
		for (VFill &f : g_fills)
			if (!f.note)
			{
				// our line is NOW_BAR_DX right of the DE's: the engine's timing may still be the DE's, so a note sung from
				// its start first reports a hit when the line is up to that far in; such a start is the note's start
				f.note = note, f.u0 = u <= kVNowSnap ? 0.0f : u, f.u1 = u, f.sp = vocal_sp(), f.last = t, f.lastx = left;
				if (g_vfill_logs < 40)
				{
					++g_vfill_logs;
					log("vocals: fill starts on note %p at %.1f of %.1f, left %.1f (t %.3f)", note, u, w, left, t);
				}
				return;
			}
	}


	// 2.08: the fill / trail sprites change texture by length, so they are told apart by the whole family
	bool is_fill_tex(uint32_t tex)
	{
		for (uint32_t t : kVFillTex)
			if (t == tex)
				return true;
		return false;
	}

	bool is_swell_tex(uint32_t tex)
	{
		for (uint32_t t : kVSwellTex)
			if (t == tex)
				return true;
		return false;
	}

	// 2.08: what each fill sprite drew this frame (root units, before the FILL_PAD), for its swell (2.16; 2.08-2.15 its
	// trail) and (2.16) its star power ring; at_l / at_r: the stretch reaches the note's own left / right wall
	struct FillDrawn { double t; float x0, x1, y0, y1, a; bool sp, at_l, at_r; };
	FillDrawn g_fill_drawn[kFills] = {};

	// a pool sprite: laid over its stretch (slot by first sight), hidden when free
	void vocal_fill(void *e)
	{
		vocal_fill_tick();
		int slot = -1;
		for (int i = 0; i < kFills && slot < 0; ++i)
			if (g_fill_sprite[i] == e)
				slot = i;
		for (int i = 0; i < kFills && slot < 0; ++i)
			if (!g_fill_sprite[i])
				g_fill_sprite[i] = e, slot = i;
		const VFill *f = slot >= 0 && g_fills[slot].note ? &g_fills[slot] : nullptr;
		if (!f)
		{
			set_alpha(e, 0.0f);
			return;
		}
		float left, w, cy, ix0, ix1, iy0, iy1;
		if (is_slide(f->note) || !note_root(f->note, left, w, cy) ||
		    !note_inside(f->note, ix0, ix1, iy0, iy1))
		{
			set_alpha(e, 0.0f);
			return;
		}
		// 1.94 (user 2026-11-07: "the filled boxes never can be outside the box ... as tall as the rectangle itself so it
		// touches the walls"): the stretch, clamped to the rectangle's inside plus kVFillOverlap into each wall; a stretch
		// from the note's start begins at its left wall
		float x0 = left + f->u0, x1 = left + (f->u1 - f->u0 < 0.5f ? f->u0 + 0.5f : f->u1);
		const float lo = ix0, hi = ix1;   // 2.14: the outline's outer box (note_inside), no overlap needed
		x0 = x0 < lo ? lo : x0;
		x1 = x1 > hi ? hi : x1;
		if (x0 < g_win_left)   // the window clips the notes there; the root doesn't clip the fill
			x0 = g_win_left;
		if (x1 > g_win_right)
			x1 = g_win_right;
		const float len = x1 - x0;
		// 2.05 (user 2026-11-10: WoR's sung notes look blurred): up and down the fill covers the walls and a little
		// beyond (kVFillOverlapY), its texture soft at those edges (tools/wor_vocals.py _fill_tex)
		// 2.14: the outline's box exactly; the texture adds the soft top / bottom and glow in the kVFillPad above / below
		const float y0 = iy0, y1 = iy1;
		if (len <= 0.0f || y1 <= y0)
		{
			set_alpha(e, 0.0f);
			return;
		}
		// 1.95 diagnostics (user 2026-11-07, screenshot: a note crossing the line already filled to its end, "the animation
		// should still be slower"; every stretch ends AT the line when computed, so the drawn sprite differs from what we
		// set): what the sprite holds at this hook against what we set last frame, and its tween targets
		{
			static float set_x[kFills] = {}, set_len[kFills] = {};
			static int drift_logs = 0;
			const float px = f32(e, kElementPos), sx = f32(e, kElementScale);
			if (drift_logs < 30 && set_len[slot] > 0.0f && (fabsf(px - set_x[slot]) > 0.5f || fabsf(sx - set_len[slot]) > 0.5f))
				++drift_logs, log("vocals: fill sprite %d drifted: pos %.1f (set %.1f, target %.1f) scale %.2f (set %.2f, target %.2f); "
				                  "now pos %.1f len %.2f, u %.1f..%.1f", slot, px, set_x[slot], f32(e, kElementPosTarget), sx,
				                  set_len[slot], f32(e, kElementScaleTarget), x0, len, f->u0, f->u1);
			set_x[slot] = x0, set_len[slot] = len;
		}
		// 1.97: x scaled by s, this sprite draws over [pos, pos + s] (as the notes, see note_span; 1.93's test 3 read
		// [pos - s, pos] against note boxes that were themselves one width off): the stretch's LEFT end is the position;
		// y centred (just 0)
		const float ym = 0.5f * (y0 + y1);
		// 2.08 (mock_vocal_cal_v1 C): the stretch's box blurred on all four edges; the band's texture holds the blur, its
		// sprite kVFillPad wider than the box on every side
		{
			constexpr int nb = sizeof(kVFillTex) / sizeof(kVFillTex[0]);
			int band = 0;
			while (band + 1 < nb && len >= kVFillBand[band + 1])
				++band;
			set_texture_keep_dims(e, kVFillTex[band]);
		}
		// 2.14: hard ends, so the sprite spans the stretch exactly along the note (the pad is above / below only)
		const float px0 = x0, plen = len;
		reinterpret_cast<SetPosFn>(kSetPos)(e, nullptr, px0, ym, 1);
		// the length by SCALE (the sprite is 1 wide in the desc): the 1.93 test frames showed SetDims changes the field
		// (46.2 in the log) but not the drawn quad (1 px ticks at each sung note's start); the phrase box grows by scale too.
		// The height likewise: the desc's kPaintH scaled to the rectangle's inside (2.08: + the pad)
		const float sy = (y1 - y0 + 2.0f * kVFillPad) / kPaintH;
		reinterpret_cast<SetScaleFn>(kSetScale)(e, nullptr, plen, sy, 0, 0);
		// 1.95: and the tween targets (as the needle, 1.50): left stale, the per-frame tween can carry the sprite toward an
		// old fill's length / place
		f32(e, kElementPosTarget) = px0, f32(e, kElementPosTarget + 4) = ym;
		f32(e, kElementScaleTarget) = plen, f32(e, kElementScaleTarget + 4) = sy;
		// the outline's own colour; 2.08 (mock_vocal_cal_v1 B / C: WoR's star power sung fill 56,255,255): a stretch begun
		// in star power is cyan
		reinterpret_cast<SetRgbaFn>(kSetRgba)(e, nullptr, f->sp ? kPaintSpRgba : kPaintRgba, 1);
		// 1.94 (user 2026-11-07: "make sure the sync is perfect so it fades with vocal notes"): the note's own alpha byte,
		// as vocal_edge_fade wrote it this frame (the notes update before the pool sprites, which come last in the root).
		// 1.93 recomputed edge_alpha from the fill's own (scroll-corrected) x: runs 061305 / 063144 measured the fill up to
		// ~0.1 off its note's alpha in the fade zone (about a frame of fade)
		const float na = static_cast<float>(*reinterpret_cast<const uint32_t *>(field(f->note, kElementRgbaTarget)) >> 24) / 255.0f;
		set_alpha(e, na);
		if (slot >= 0 && slot < kFills)
			g_fill_drawn[slot] = { now(), x0, x1, y0, y1, na, f->sp, x0 <= lo + 0.01f, x1 >= hi - 0.01f };
	}
