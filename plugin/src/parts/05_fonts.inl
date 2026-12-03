// Fix 3 / 3b: font table bounds, the resident numeral font.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	// Gives the unload loop the add loop's bounds (read now: the DE patches them after the plugin loads).
	void fix_font_bounds()
	{
		const uint32_t s = read32(kAddLoopStart), e = read32(kAddLoopEnd);
		const uint32_t us = read32(kUnloadStarts[0]), ue = read32(kUnloadEnd);
		log("font table: add loop %08x..%08x, unload loop %08x..%08x", s, e, us, ue);
		if (us == s && ue == e)
		{
			log("font table: consistent, nothing to do");
			return;
		}
		if (e <= s || (e - s) % kFontEntry != 0 || !readable(s, e - s))
		{
			log("font table: add loop bounds look wrong, left alone");
			return;
		}
		for (uintptr_t a : kUnloadStarts)
			if (read32(a) == kFontTable || read32(a) == us)
				write32(a, s);
		write32(kUnloadEnd, e);
		log("font table: unload loop now %08x..%08x (%u slots)", read32(kUnloadStarts[0]), read32(kUnloadEnd), (e - s) / kFontEntry);
	}

	using UnloadFontFn = uint32_t(__cdecl *)(uint32_t font);
	UnloadFontFn g_unload_font = nullptr;
	bool g_font_fixed = false;

	using LoadFontFn = void *(__cdecl *)(uint32_t font, void *data, uint32_t zero, uint32_t size, uint32_t flags,
	                                     uint32_t b1, uint32_t b2);
	LoadFontFn g_load_font = nullptr;
	void *g_font_copy = nullptr;     // our font's file data, private and never freed (the font object lives in it)

	void *__cdecl load_font_hook(uint32_t font, void *data, uint32_t zero, uint32_t size, uint32_t flags, uint32_t b1,
	                             uint32_t b2)
	{
		if (font == kScoreFont && !g_font_copy && data && size > 0x20000 && size < 0x1000000 && readable(
		        reinterpret_cast<uintptr_t>(data), size))
		{
			void *copy = VirtualAlloc(nullptr, size, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
			if (copy)
			{
				memcpy(copy, data, size);
				void *f = g_load_font(font, copy, zero, size, flags, b1, b2);
				if (f)
					g_font_copy = copy;
				else
					VirtualFree(copy, 0, MEM_RELEASE);
				log("score font: %s (%u bytes, font %p)", f ? "loaded from a resident copy" : "copy load failed", size, f);
				if (f)
					return f;
			}
		}
		else if (font == kScoreFont && !g_font_copy)
			log("score font: unexpected load arguments (data %p, size %u), left to the game", data, size);
		return g_load_font(font, data, zero, size, flags, b1, b2);
	}

	uint32_t __cdecl unload_font_hook(uint32_t font)
	{
		if (!g_font_fixed)
		{
			g_font_fixed = true;
			fix_font_bounds();
		}
		if (font == kScoreFont && g_font_copy)
		{
			log("score font: unload skipped (resident)");
			return 0;
		}
		return g_unload_font(font);
	}
