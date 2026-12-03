// vocals: edge fade, ultrawide glow widening, singing test, SP star.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	// per element, every frame: notes (by their centre) and lyrics (the window's other child's children, by their x) fade
	// toward the window's clip edges (edge_alpha)
	void vocal_edge_fade(void *e)
	{
		if (is_vocal_note(texture_of(e)))
		{
			void *ns = *reinterpret_cast<void **>(field(e, kElementParent));
			void *win = ns ? *reinterpret_cast<void **>(field(ns, kElementParent)) : nullptr;
			if (!win)
				return;
			g_vns = ns, g_vwin = win, g_vwin_t = now();
			uw_widen(win);
			g_win_left = f32(win, kElementPos);
			g_win_right = g_win_left + f32(win, kElementDims) * f32(win, kElementScale);
			float l, w, c;
			if (note_root(e, l, w, c))
			{
				if (g_uw_win == win && g_uw_spawn_logs < 6 && l > g_fade_right - 40.0f)
				{
					++g_uw_spawn_logs;          // where notes enter, to move the spawn to the screen edge
					log("ultrawide: note %p enters at root x %.1f (w %.1f), window right %.1f, fade right %.1f, t %.3f",
					    e, l, w, g_win_right, g_fade_right, now());
				}
				// the notes ignore the element alpha (band run 044314: full bright at the clip edge); their rgba's alpha
				// byte is what draws: scaled here (the engine's colour changes reset it, re-applied the next frame)
				const uint32_t rgba = *reinterpret_cast<uint32_t *>(field(e, kElementRgbaTarget));
				const uint32_t a = static_cast<uint32_t>(edge_alpha(l + 0.5f * w) * 255.0f + 0.5f);
				if ((rgba >> 24) != a)
					reinterpret_cast<SetRgbaFn>(kSetRgba)(e, nullptr, (rgba & 0x00ffffffu) | (a << 24), 1);
				set_alpha(e, 1.0f);
			}
			return;
		}
		if (!g_vwin || now() - g_vwin_t > 0.5)
			return;
		// lyrics: anything under the window but outside note_scale, up to 5 levels down; x = the window's left edge + the
		// positions on the way (band run 044314: not direct children of the lyrics container, the first try matched none)
		// (band run 045835: still none matched outside note_scale; the words scroll with the notes, so they are text
		// elements under note_scale: those are taken too, text only (the notes there have textures))
		float x = f32(e, kElementPos);
		int depth = 1;
		bool in_notes = false;
		void *p = *reinterpret_cast<void **>(field(e, kElementParent));
		while (p && p != g_vwin && depth < 6)
		{
			in_notes |= p == g_vns;
			x += f32(p, kElementPos);
			p = *reinterpret_cast<void **>(field(p, kElementParent));
			++depth;
		}
		if (p != g_vwin)
			return;
		if (in_notes ? texture_of(e) != 0 : depth < 3)   // depth 1-2 outside note_scale: the window's own containers
			return;
		x += g_win_left;
		const float a = edge_alpha(x);
		set_alpha(e, a);
		const uint32_t rgba = *reinterpret_cast<uint32_t *>(field(e, kElementRgbaTarget));
		// text: by its colour too (as the notes). 1.96 (user 2026-11-08: "lyrics are only showing near the strike line and
		// are hidden on the highway"): 1.95 wrote the faded alpha into the colour and then skipped any colour whose alpha
		// was 0, so a word spawned at the right clip edge (alpha 0 there, log: "pos 1280 ... alpha 0.00") stayed at 0 until
		// the DE recoloured it at the line. Now the DE's own alpha byte is remembered per element (a colour alpha that isn't
		// the one we wrote last is the DE's) and the colour gets DE alpha x fade
		if (texture_of(e) == 0)
		{
			// 2.14 (user 2026-12-02 on run 002213: "artifacts in the lyrics"; upcoming words missing right of the line):
			// 96 entries reused round robin; the ultrawide window keeps far more elements alive (longer lookahead, kept to
			// the screen's left edge), so live words were evicted and re-entered with our faded alpha (0 at the spawn edge)
			// taken as the DE's. Now 512 entries, a new element takes the stalest one (unseen longest)
			struct TextFade { void *e; double t; float x, a; uint8_t wrote, base; };
			constexpr int kTextFades = 512;
			static TextFade cache[kTextFades] = {};
			static int live_evicts = 0;
			const double tn = now();
			TextFade *c = nullptr, *stale = &cache[0];
			for (TextFade &t : cache)
			{
				if (t.e == e)
				{
					c = &t;
					break;
				}
				if (t.t < stale->t)
					stale = &t;
			}
			const uint8_t cur = static_cast<uint8_t>(rgba >> 24);
			if (!c)
			{
				if (stale->e && tn - stale->t < 0.2 && live_evicts < 10)
					++live_evicts, log("vocals: text fade cache full: evicting %p seen %.0f ms ago", stale->e, (tn - stale->t) * 1000.0);
				c = stale, c->e = e, c->base = cur, c->wrote = cur;
			}
			else if (cur != c->wrote)
				c->base = cur;
			c->t = tn, c->x = x, c->a = a;
			// 2.14 diagnostics: every 2 s (20 times), the live text elements (seen this last 0.1 s): root x, the DE's alpha,
			// our fade
			{
				static double sum_t = 0.0;
				static int sums = 0;
				if (sums < 20 && tn - sum_t > 2.0)
				{
					sum_t = tn, ++sums;
					char buf[1400];
					int k = 0, live = 0;
					for (const TextFade &t : cache)
						if (t.e && tn - t.t < 0.1)
						{
							++live;
							if (k < 1300)
								k += snprintf(buf + k, sizeof(buf) - k, " %.0f:%u/%.2f", t.x, t.base, t.a);
						}
					buf[k] = 0;
					log("vocals: text fades t %.1f, %d live (x:DE alpha/fade):%s", tn, live, buf);
				}
			}
			const uint8_t want = static_cast<uint8_t>(c->base * a + 0.5f);
			if (cur != want)
				reinterpret_cast<SetRgbaFn>(kSetRgba)(e, nullptr, (rgba & 0x00ffffffu) | (static_cast<uint32_t>(want) << 24), 1);
			c->wrote = want;
		}
		static void *seen[20] = {};
		static int n = 0;
		bool s = false;
		for (int i = 0; i < n; ++i)
			s = s || seen[i] == e;
		if (!s && n < 20)
		{
			seen[n++] = e;
			log("vocals: lyric element %p depth %d pos %.1f,%.1f dims %.1f x %.1f tex %08x rgba %08x -> root x %.1f, alpha %.2f", e,
			    depth, f32(e, kElementPos), f32(e, kElementPos + 4), f32(e, kElementDims), f32(e, kElementDims + 4), texture_of(e),
			    rgba, x, a);
		}
	}


	// 2.13 ultrawide (mock_ultrawide_v1 row 4: "SP glows fading at the screen edge"): the top glow and the one under the
	// lyrics (children of the desc root, just -1, canvas x = pos + kVRootX) end short of the 16:9 right edge; wider than
	// 16:9 each is stretched from its left end so its fade ends 40 units before the screen's right edge.
	// 2.15: by its x scale. 2.13 set the dims (logged "-> ..1453.3"), but runs 000726, 002213 and 023418 drew both glows
	// at their desc size (the one under the lyrics faded out by px 2180 = its own 96..1264 box); every sprite this plugin
	// sizes per frame (fills, trails, paint) goes by the scale. Checked every update; the dims and scale logged once
	// each while star power shows it, to see what the draw gets.
	// 2.17 (polish 4.2, mock_kick_glow_v1 variant B, approved): 2.15's scale showed (runs 131848 / 121532: x scale 1.205 /
	// 1.162) but the BOX ended 40 short of the edge and the textures carry WoR's own fade (alpha 0 at u ~0.97), so both
	// glows were gone by px ~2420, and the one under the lyrics kept its 16:9 start (canvas 96, visible from px ~560)
	// while the lines and the lyric band run px 0..2560. Now each box ends at the screen's right edge (1280 + ext), so
	// WoR's fade ends there; the top glow keeps its start at the now line, the one under the lyrics starts at the left
	// edge (-ext): its pos moves there
	// 2.19b (user 2026-12-02, mock_top_glow_mirror_v1 approved): the top glow is symmetric about the screen centre now
	// (its 16:9 box 0..1280, behind the meter panel), so both glows go the same way: box -ext..1280 + ext
	void uw_glow_widen(void *e)
	{
		const float ext = ultrawide_ext();
		if (ext <= 0.0f)
			return;
		const float dw = f32(e, kElementDims), sx = f32(e, kElementScale), w = dw * sx;
		if (!(dw > 1.0f) || !(sx > 0.0f) || dw > 1300.0f)
			return;
		float x0 = f32(e, kElementPos) + kVRootX;
		if (fabsf(x0 + ext) > 0.01f)
		{
			static int pos_logs = 0;
			if (pos_logs++ < 2)
				log("ultrawide: star power glow %p moved: canvas x %.1f -> %.1f", e, x0, -ext);
			reinterpret_cast<SetPosFn>(kSetPos)(e, nullptr, -ext - kVRootX, f32(e, kElementPos + 4), 1);
			x0 = -ext;
		}
		const float want = 1280.0f + ext - x0;
		if (want <= dw)
			return;
		const float k = want / dw;
		if (fabsf(sx - k) > 1e-3f)
			reinterpret_cast<SetScaleFn>(kSetScale)(e, nullptr, k, f32(e, kElementScale + 4), 0, 0);
		static void *logged[4] = {};
		static int logs = 0, sp_logs = 0;
		if (logs < 4 && fabsf(sx - k) > 1e-3f)
		{
			bool seen = false;
			for (int i = 0; i < logs; ++i)
				seen = seen || logged[i] == e;
			if (!seen)
				logged[logs++] = e, log("ultrawide: star power glow %p canvas x %.1f..%.1f -> ..%.1f (x scale %.3f -> %.3f)", e, x0,
				                        x0 + w, x0 + want, sx, k);
		}
		if (sp_logs < 2 && f32(e, kElementAlpha) > 0.5f)
		{
			static void *sp_seen[2] = {};
			if (sp_seen[0] != e && sp_seen[1] != e)
			{
				sp_seen[sp_logs++] = e;
				log("ultrawide: star power glow %p shown: dims %.1f x %.1f, scale %.3f x %.3f, canvas x %.1f..%.1f", e, dw,
				    f32(e, kElementDims + 4), f32(e, kElementScale), f32(e, kElementScale + 4), x0,
				    x0 + dw * f32(e, kElementScale));
			}
		}
	}

	// the star power glow bands: fade in / out with the flag
	void vocal_sp_glow(void *e, bool inverse = false)
	{
		const float target = vocal_sp() != inverse ? 1.0f : 0.0f;
		float a = f32(e, kElementAlpha);
		a += (target - a) * 0.15f;
		if (fabsf(a - target) < 0.01f)
			a = target;
		set_alpha(e, a);
	}

	// 2.22 (user 2026-12-03: "the spinning star on vocals with SP on only appear when the player sings, just like the
	// vocal fireball"): the DE's own star was one of the SP comet's "base" emitters (vocals_comet_particle_effects), like
	// the fireball (our small yellow sparks), which the engine runs only while the singer sings; our sprite (2.10) came
	// in with the star power flag alone. The engine's emitter switch is native (set up at 0x470e80, per frame behind the
	// protector), so the plugin's own singing signal is used: the scoring's on-pitch counter (hits [+c808] up in the last
	// 0.06 s and no missed tick since: the fills' rule, read live, as the comet follows the voice now)
	bool vocal_singing_now()
	{
		static uint32_t last_hits = 0, last_ticks = 0;
		static double hit_t = -1.0, miss_t = -1.0;
		const double t = now();
		uint32_t hits = 0, ticks = 0;
		if (!vocal_counts(hits, ticks))
			return false;
		if (hits < last_hits || ticks < last_ticks)   // a phrase's end zeroes both
			last_hits = last_ticks = 0;
		if (hits > last_hits)
			hit_t = t;
		else if (ticks > last_ticks)
			miss_t = t;
		last_hits = hits, last_ticks = ticks;
		return hit_t >= 0.0 && t - hit_t <= 0.06 && !(miss_t > hit_t);
	}

	// the spinning star power star: in while star power is on AND the singer sings (fast in, out over ~0.25 s like the
	// fireball's 0.2 s sparks), turning STAR_SPIN deg/s
	void vocal_sp_star(void *e)
	{
		const bool sing = vocal_singing_now(), on = vocal_sp() && sing;
		static bool was_on = false;
		static int logs = 0;
		if (on != was_on && logs < 12)
			++logs, log("vocals: SP star %s (star power %d, singing %d, t %.3f)", on ? "in" : "out", vocal_sp() ? 1 : 0,
			            sing ? 1 : 0, now());
		was_on = on;
		const float target = on ? 1.0f : 0.0f;
		float a = f32(e, kElementAlpha);
		a += (target - a) * (target > a ? 0.5f : 0.15f);
		if (fabsf(a - target) < 0.01f)
			a = target;
		set_alpha(e, a);
		set_rot(e, static_cast<float>(fmod(now() * kVStarSpin, 6.283185307179586)));
	}
