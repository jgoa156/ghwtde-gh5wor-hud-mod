// patch-site checks, set_lights install, write / readable helpers.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	bool sites_match()
	{
		for (const Site &s : kSites)
		{
			if (memcmp(reinterpret_cast<const void *>(s.addr), s.bytes, s.len) != 0)
			{
				log("inert: %s at 0x%08x does not match this game build", s.what, static_cast<unsigned>(s.addr));
				return false;
			}
		}
		if (*reinterpret_cast<const double *>(kHalf) != 0.5)
		{
			log("inert: constant at 0x%08x is not 0.5", static_cast<unsigned>(kHalf));
			return false;
		}
		return true;
	}

	bool install_set_lights()
	{
		// trampoline: the first 5 bytes (push ebx; push ebp; push esi; mov esi, ecx) + jmp back
		uint8_t *tramp = static_cast<uint8_t *>(VirtualAlloc(nullptr, 16, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE));
		if (!tramp)
			return false;
		memcpy(tramp, reinterpret_cast<const void *>(kSetLights), 5);
		tramp[5] = 0xE9;
		*reinterpret_cast<int32_t *>(tramp + 6) = static_cast<int32_t>((kSetLights + 5) - reinterpret_cast<uintptr_t>(tramp + 10));
		g_original = reinterpret_cast<SetLightsFn>(tramp);

		DWORD old = 0;
		if (!VirtualProtect(reinterpret_cast<void *>(kSetLights), 5, PAGE_EXECUTE_READWRITE, &old))
			return false;
		uint8_t *p = reinterpret_cast<uint8_t *>(kSetLights);
		p[0] = 0xE9;
		*reinterpret_cast<int32_t *>(p + 1) = static_cast<int32_t>(reinterpret_cast<uintptr_t>(&set_lights_hook) - (kSetLights + 5));
		VirtualProtect(p, 5, old, &old);
		FlushInstructionCache(GetCurrentProcess(), p, 5);
		return true;
	}

	uint32_t read32(uintptr_t a) { return *reinterpret_cast<const uint32_t *>(a); }

	void write32(uintptr_t a, uint32_t v)
	{
		DWORD old = 0;
		VirtualProtect(reinterpret_cast<void *>(a), 4, PAGE_EXECUTE_READWRITE, &old);
		*reinterpret_cast<uint32_t *>(a) = v;
		VirtualProtect(reinterpret_cast<void *>(a), 4, old, &old);
		FlushInstructionCache(GetCurrentProcess(), reinterpret_cast<void *>(a), 4);
	}

	bool readable(uint32_t a, uint32_t n)
	{
		MEMORY_BASIC_INFORMATION mi{};
		for (uint32_t p = a; p < a + n; p = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(mi.BaseAddress) + mi.RegionSize))
		{
			if (!VirtualQuery(reinterpret_cast<void *>(static_cast<uintptr_t>(p)), &mi, sizeof(mi)) || mi.State != MEM_COMMIT ||
			    (mi.Protect & (PAGE_NOACCESS | PAGE_GUARD)))
				return false;
		}
		return true;
	}
