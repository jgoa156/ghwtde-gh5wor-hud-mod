// vocals: the highway clock hook and the frozen lag.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	// 2.19 (user 2026-12-02: "vocal notes are indeed having a delay when filling the notes"; "Build all four"): the
	// highway runs on its own clock, not the scoring's (GHWT_Definitive.exe): the highway owner (vtable 0xa11c8c) sets
	// [+0x1550c] = song ms + [+0x155b8] every frame at 0x4709c0, the float being Options.VocalsVisualLag (AspyrConfig.xml,
	// default -275, read at 0x47184b; -315 on this machine), and every note's and word's x comes from that clock
	// (0x46e2d9); the scoring player (vtable 0xa11d14, another object) keeps [+0xc7f4] = song ms + [+0xc86c]
	// (Options.VocalsPitchDetectionLag, 0x473e0d). 1.97 measured the scoring ~375 ms ahead of our line (fills began
	// 368..381 ms after the engine's note start), and 1.97-2.18 held the fill back that long (kVEngineLead): the fill
	// came late. Now the highway's lag is raised instead (hooked before 0x4709c0 reads it): the notes and words reach our
	// line when the engine scores them and the fill reads the live state. Spawn, kill and widths are the engine's own
	// (the whole clock moves, nothing is placed). The start is this machine's 375 ms; each note the engine starts measures
	// what is left (the note's left end vs where it should be) and the lag follows it slowly, so another calibration
	// converges in a few notes.
	// 2.19a (runs 225211 / 225326: every note "highway clock not live", the 0x4709c0 hook never ran): GHWTDE.dll puts its
	// own clock function in the owner's vtable slot 11 (0xa11cb8; GHWTDE.dll+0x76be0: [+0x1550c] = song ms + its own
	// offset + [+0x155b8], the same lag field, read every frame), so 0x4709c0 never runs with the DE. The SLOT is taken
	// instead (vhw_slot_take, from the vocal tick), chaining to whatever was there: the DE's function, or 0x4709c0
	// without the DE. No code bytes are patched.
	// 2.19b (runs 225926 / 230108, user 2026-12-02: "freeze the lag too"): the clock ran, but the per-note measurement
	// paired notes with elements far from the line (left 195.7 / 255.9 / -486.8) and walked the lag 375 -> 551 ms. The
	// measurement is gone; the lag is a constant +375 ms over the player's own VocalsVisualLag.
	constexpr uintptr_t kVHwSlot = 0xa11cb8;   // void __thiscall (highway owner): its clock, per frame
	constexpr size_t kVHwNow = 0x1550c, kVHwLag = 0x155b8;
	constexpr float kVLagMs = 375.0f;          // added to Options.VocalsVisualLag (1.97's measured scoring lead)
	using VHwTimeFn = void(__fastcall *)(void *hw, void *edx);
	VHwTimeFn g_vhw_time = nullptr;
	void *g_vhw = nullptr;
	double g_vhw_t = 0.0;
	struct VHwSlot { void *hw; float base, written; };
	VHwSlot g_vhw_slots[4] = {};
	int g_vhw_next = 0, g_vhw_logs = 0;

	bool vocal_clock_live()
	{
		return g_vhw_time && g_vhw && now() - g_vhw_t < 0.5;
	}

	void __fastcall vhw_time_hook(void *hw, void *edx)
	{
		float *lag = reinterpret_cast<float *>(field(hw, kVHwLag));
		VHwSlot *s = nullptr;
		for (VHwSlot &x : g_vhw_slots)
			if (x.hw == hw)
				s = &x;
		const bool fresh = !s;
		if (!s)
		{
			s = &g_vhw_slots[g_vhw_next++ % 4];
			s->hw = hw;
			s->written = 1e30f;
		}
		// the engine wrote it (a new highway, or the song restarted): that is the player's own calibration
		if (*lag != s->written)
		{
			s->base = *lag;
			if (g_vhw_logs < 8)
			{
				++g_vhw_logs;
				const int32_t bits = vocal_i32(0xc86c);   // the scoring player's float (0 when none yet)
				float score_lag;
				memcpy(&score_lag, &bits, sizeof(score_lag));
				log("vocals: highway clock %p%s: VocalsVisualLag %.0f ms -> %.0f (+%.0f), scoring lag %.0f ms, clocks: highway %d, "
				    "scoring %d ms", hw, fresh ? "" : " (lag reset by the engine)", s->base, s->base + kVLagMs, kVLagMs, score_lag,
				    *reinterpret_cast<int32_t *>(field(hw, kVHwNow)), vocal_i32(0xc7f4));
			}
		}
		if (fabsf(s->base) < 5000.0f)
		{
			*lag = s->base + kVLagMs;
			s->written = *lag;
			g_vhw = hw, g_vhw_t = now();
		}
		g_vhw_time(hw, edx);
	}

	// 2.19a: the owner's vtable slot -> vhw_time_hook, chaining to what it held; again whenever it isn't ours
	void vhw_slot_take()
	{
		static int logs = 0;
		void **slot = reinterpret_cast<void **>(kVHwSlot);
		void *cur = *slot, *ours = reinterpret_cast<void *>(&vhw_time_hook);
		if (cur == ours || !cur)
			return;
		DWORD old;
		if (!VirtualProtect(slot, sizeof(void *), PAGE_READWRITE, &old))
		{
			if (logs < 8)
				++logs, log("vocals: highway clock slot %08x NOT taken (VirtualProtect failed)", static_cast<unsigned>(kVHwSlot));
			return;
		}
		g_vhw_time = reinterpret_cast<VHwTimeFn>(cur);
		*slot = ours;
		VirtualProtect(slot, sizeof(void *), old, &old);
		if (logs < 8)
		{
			++logs;
			HMODULE m = nullptr;
			char name[MAX_PATH] = "?";
			if (GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
			                       static_cast<LPCSTR>(cur), &m))
				GetModuleFileNameA(m, name, MAX_PATH);
			const char *base = strrchr(name, '\\');
			log("vocals: highway clock slot %08x taken (lag +%.0f ms), chaining to %p (%s +%x)",
			    static_cast<unsigned>(kVHwSlot), kVLagMs, cur, base ? base + 1 : name,
			    static_cast<unsigned>(reinterpret_cast<uintptr_t>(cur) - reinterpret_cast<uintptr_t>(m)));
		}
	}

	float g_vspeed = 0.0f;        // the notes' scroll, root units per second (negative: they move left)
	double g_vspeed_t = 0.0;
	int g_vspeed_logs = 0;
