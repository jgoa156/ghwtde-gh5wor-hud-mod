// init(): every hook, in install order.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	void init(HMODULE self)
	{
		char path[MAX_PATH] = {};
		GetModuleFileNameA(nullptr, path, MAX_PATH);
		if (char *slash = strrchr(path, '\\'))
			strcpy_s(slash + 1, MAX_PATH - (slash + 1 - path), "wor_hud_fixes.log");
		// 1.43: keep the previous session's logs (a crash's logs were lost to the next launch, 2026-10-22):
		// wor_hud_fixes.log -> .prev.log, and the DE's Logs\debug.txt -> debug.prev.txt when it still holds the
		// last session (the DE may already have restarted it; the copy is then just this boot's start)
		char prev[MAX_PATH];
		sprintf_s(prev, "%.*s.prev.log", static_cast<int>(strlen(path) - 4), path);
		const bool kept_log = CopyFileA(path, prev, FALSE) != 0;
		fopen_s(&g_log, path, "w");
#ifdef WOR_DEV
		log("wor_hud_fixes " WOR_HUD_FIXES_VERSION " dev (GH5 / WoR HUD; test harness on)");
#else
		log("wor_hud_fixes " WOR_HUD_FIXES_VERSION " (GH5 / WoR HUD)");
#endif
		log("previous session log kept: wor_hud_fixes.prev.log %s", kept_log ? "yes" : "no");
		watch_crashes();
		if (!sites_match())
			return;
		log(install_set_lights() ? "streak lights: patched (WoR colours, x1 pink, own texture names)"
		                         : "streak lights: patch failed (VirtualProtect)");
		const bool sp = install_call(kSpCall1, reinterpret_cast<void *>(&sp_set_texture_hook)) &&
		                install_call(kSpCall2, reinterpret_cast<void *>(&sp_set_texture_hook));
		log(sp ? "star power fill: patched (own texture names)" : "star power fill: patch failed (VirtualProtect)");
		// push ecx; push edi; mov edi, [esp+0xc] = 6 bytes of whole instructions
		g_unload_font = reinterpret_cast<UnloadFontFn>(install_jmp(kUnloadFont, 6, reinterpret_cast<void *>(&unload_font_hook)));
		g_load_font = reinterpret_cast<LoadFontFn>(install_jmp(kLoadFont, 5, reinterpret_cast<void *>(&load_font_hook)));
		log(g_load_font ? "score font: load hooked (kept resident)" : "score font: load hook failed");
		log(g_unload_font ? "font unload: hooked (bounds fixed on first use)" : "font unload: hook failed");
		// push ecx; push ebx; push esi; mov esi, ecx = 5 bytes of whole instructions
		g_tube_update = reinterpret_cast<TubeUpdateFn>(install_jmp(kTubeUpdate, 5, reinterpret_cast<void *>(&tube_update_hook)));
		log(g_tube_update ? "star power fill: smooth fill hooked" : "star power fill: smooth fill hook failed");
		// mov eax, fs:[0] = 6 bytes, one whole instruction (1.89 test run: the bot's ticks go through 0x4725f0 / 0x473c60,
		// not the 0x4727d0 first hooked, so the hook sits on their common caller)
		g_vocal_tick = reinterpret_cast<VocalTickFn>(install_jmp(kVocalTick, 6, reinterpret_cast<void *>(&vocal_tick_hook)));
		log(g_vocal_tick ? "vocals: phrase tracker hooked (live phrase box)" : "vocals: phrase tracker hook failed");
		// 2.19a: the highway clock is taken through the owner's vtable slot at the first vocal frame (vhw_slot_take), not
		// by patching 0x4709c0 (GHWTDE.dll replaces that slot); until then the fill waits 1.97's lead, as in 2.18
		log("vocals: highway clock: vtable slot %08x taken at the first vocal frame (lag +%.0f ms: notes and words reach "
		    "the line when the engine scores them)", static_cast<unsigned>(kVHwSlot), kVLagMs);
		// push esi; mov esi, ecx; mov eax, [esi+8] = 6 bytes of whole instructions
		QueryPerformanceFrequency(&g_qpf);
		g_element_update = reinterpret_cast<ElementUpdateFn>(install_jmp(kElementUpdate, 6, reinterpret_cast<void *>(&element_update_hook)));
		log(g_element_update ? "star power effects: per-frame hook installed" : "star power effects: per-frame hook failed");
		g_set_texture = reinterpret_cast<SetTextureFn>(install_jmp(kSetTexture, 7, reinterpret_cast<void *>(&set_texture_hook)));
		log(g_set_texture ? "multiplier: SetTexture hooked (no highway instrument icon on our badges)" : "multiplier: SetTexture hook failed");
		// mov eax, fs:[0] = 6 bytes, one whole instruction
		g_set_parent = reinterpret_cast<SetParentFn>(install_jmp(kSetParent, 6, reinterpret_cast<void *>(&set_parent_hook)));
		log(g_set_parent ? "missing parents: SetParent guarded" : "missing parents: SetParent hook failed");
		g_particle_tramp = install_jmp(kParticleRead, 8, reinterpret_cast<void *>(&particle_hook));
		// sub esp, 8; push esi; mov esi, ecx = 6 bytes of whole instructions
		log(g_particle_tramp ? "star power burst: particle sizes hooked (WoR sizes)" : "star power burst: hook failed");
		{
			const uint8_t *call = reinterpret_cast<const uint8_t *>(kScoreFmtCall);
			const uintptr_t target = kScoreFmtCall + 5 + *reinterpret_cast<const int32_t *>(call + 1);
			const bool ok = target == kSnwprintf && install_call(kScoreFmtCall, reinterpret_cast<void *>(&score_text_hook));
			log(ok ? "score text: thousands separators hooked" : "score text: hook failed (unexpected call target)");
		}
		(void)self;
	}
