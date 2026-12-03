// vocals: the scoring object, phrase level, phrase box fill.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	// 1.89 (user 2026-11-04: the phrase box "isn't registering anything"): the DE keeps no script value for a phrase's
	// progress, but its vocal player object has it (GHWT_Definitive.exe, found 2026-11-04):
	//   0x474390 (per update, thiscall, vtable): [+c7f4] = now, [+c7f8] / [+c7fc] = the current phrase's start / end,
	//     then one of 0x473c60 / 0x4727d0 / 0x4725f0: in a phrase they count [+c80c] += 1 per note tick (0x472898,
	//     0x47274c); 0x471ff0 counts [+c808] per tick sung on pitch
	//   0x473560 (phrase end): quality = [+c808] / [+c80c] through the difficulty table, then both back to 0
	// WoR's box grows through the phrase to its result: here hits / ticks so far x the phrase's elapsed part. The object
	// is taken from the update hook, read only while it keeps updating (no stale reads after the song).
	void *g_vocal_obj = nullptr;
	double g_vocal_obj_t = 0.0;
	int32_t vocal_i32(size_t off)
	{
		return g_vocal_obj ? *reinterpret_cast<int32_t *>(field(g_vocal_obj, off)) : 0;
	}
	int g_vocal_logs = 0;

	void __fastcall vocal_tick_hook(void *vocal, void *edx)
	{
		if (vocal != g_vocal_obj && g_vocal_logs < 8)
		{
			++g_vocal_logs;
			log("vocals: phrase tracker %p (was %p)", vocal, g_vocal_obj);
		}
		g_vocal_obj = vocal;
		g_vocal_obj_t = now();
		vhw_slot_take();
		g_vocal_tick(vocal, edx);
	}

	// 1.93 (user 2026-11-07: "the precision bar needs to be the sum of all notes in the phrase, currently you're doing
	// precision per word"): [+c7f8]..[+c7fc] is the current NOTE (12240..12441 = the song's first note, 201 ms), while
	// hits / ticks run over the whole phrase (zeroed at its end). The phrase (its start, end and total note ms) comes from
	// WoR_HUD_vocal_phrase_watch (the song's <prefix>_vocals_phrases + _song_vocals); the note ms sung so far are summed
	// here from the notes the engine went through. Box = hits / ticks x note ms so far / the phrase's note ms: it grows
	// through the phrase, holds between words, and ends at the phrase's accuracy.
	bool vocal_counts(uint32_t &hits, uint32_t &ticks)
	{
		if (!g_vocal_obj || now() - g_vocal_obj_t > 0.25)
			return false;
		hits = *reinterpret_cast<uint32_t *>(field(g_vocal_obj, 0xc808));
		ticks = *reinterpret_cast<uint32_t *>(field(g_vocal_obj, 0xc80c));
		return true;
	}

	int32_t qb_int(uint32_t key, int32_t fallback)
	{
		const uint8_t *g = find_symbol(key);
		return g ? *reinterpret_cast<const int32_t *>(g + 0xc) : fallback;
	}

	float vocal_phrase_level()
	{
		if (!g_vocal_obj || now() - g_vocal_obj_t > 0.25)
			return 0.0f;
		const int32_t t = *reinterpret_cast<int32_t *>(field(g_vocal_obj, 0xc7f4));
		const int32_t s0 = *reinterpret_cast<int32_t *>(field(g_vocal_obj, 0xc7f8));
		const int32_t s1 = *reinterpret_cast<int32_t *>(field(g_vocal_obj, 0xc7fc));
		const uint32_t hit = *reinterpret_cast<uint32_t *>(field(g_vocal_obj, 0xc808));
		const uint32_t ticks = *reinterpret_cast<uint32_t *>(field(g_vocal_obj, 0xc80c));
		const int32_t p0 = qb_int(kPhraseStart, -1), p1 = qb_int(kPhraseEnd, -1), pms = qb_int(kPhraseMs, 0);
		// the notes passed in this phrase: each note the engine leaves adds its length
		static int32_t acc = 0, last_s0 = -1, last_s1 = -1, last_p0 = -2;
		if (p0 != last_p0)
			last_p0 = p0, acc = 0, last_s0 = last_s1 = -1;
		if (s0 != last_s0)
		{
			if (last_s0 >= p0 && last_s0 < p1 && last_s1 > last_s0)
				acc += last_s1 - last_s0;
			last_s0 = s0, last_s1 = s1;
		}
		if (ticks == 0 || pms <= 0 || p1 <= p0 || t < p0 || t >= p1)
			return 0.0f;
		int32_t cur = 0;
		if (s0 >= p0 && s0 < p1 && t >= s0 && s1 > s0)
			cur = (t < s1 ? t : s1) - s0;
		float q = static_cast<float>(hit) / static_cast<float>(ticks) * static_cast<float>(acc + cur) / static_cast<float>(pms);
		return q < 0.0f ? 0.0f : q > 1.0f ? 1.0f : q;
	}

	int g_vpp_logs = 0;

	void vocal_pp_fill(void *e)
	{
		if (texture_of(e) != kVPpFill)
			set_texture_keep_dims(e, kVPpFill);
		const float q = vocal_phrase_level();
		if (fabsf(f32(e, kElementScale) - q) > 1e-3f)
			reinterpret_cast<SetScaleFn>(kSetScale)(e, nullptr, q, f32(e, kElementScale + 4), 0, 0);
		const uint32_t rgba = kVPpRgba[q >= kVPpSteps[1] ? 2 : q >= kVPpSteps[0] ? 1 : 0];
		if (*reinterpret_cast<uint32_t *>(field(e, kElementRgbaTarget)) != rgba)
			reinterpret_cast<SetRgbaFn>(kSetRgba)(e, nullptr, rgba, 1);
		if (q > 0.0f && g_vpp_logs < 12)
		{
			static float last = -1.0f;
			if (q - last > 0.25f || q < last)
			{
				last = q;
				++g_vpp_logs;
				log("vocals: phrase box %.2f (hits %u / ticks %u, time %d, note %d..%d, phrase %d..%d, %d note ms)", q,
				    *reinterpret_cast<uint32_t *>(field(g_vocal_obj, 0xc808)), *reinterpret_cast<uint32_t *>(field(g_vocal_obj, 0xc80c)),
				    vocal_i32(0xc7f4), vocal_i32(0xc7f8),
				    *reinterpret_cast<int32_t *>(field(g_vocal_obj, 0xc7fc)), qb_int(kPhraseStart, -1), qb_int(kPhraseEnd, -1),
				    qb_int(kPhraseMs, 0));
			}
		}
	}
