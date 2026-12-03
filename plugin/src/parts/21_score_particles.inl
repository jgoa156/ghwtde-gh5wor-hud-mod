// score thousands separators, gem container scale, particle fix.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	// the score widget formats its number with _snwprintf(buf, 10, L"%d", value); with the WoR HUD up the number gets
	// thousands separators (WoR: "84,225"). Falls back to the game's own call when it would not fit the 10 wchar buffer.
	int __cdecl score_text_hook(wchar_t *buf, size_t count, const wchar_t *fmt, int value)
	{
		const auto orig = reinterpret_cast<int(__cdecl *)(wchar_t *, size_t, const wchar_t *, int)>(kSnwprintf);
		// 1.39: also in the 2-player modes (no 1-player star bar there): while our versus needle or battle meter is up;
		// 1.53 (user 2026-10-25: no separators in band): and while a multiplayer star power tube is up; 1.56: or any
		// of our score boxes (vocals)
		const bool ours = any_star_bar() || now() - g_vs_seen < 2.0 || now() - g_battle_seen < 2.0 ||
		                  now() - g_mp_seen < 2.0 || now() - g_score_seen < 2.0;
		if (!ours || value < 0 || count < 2)
			return orig(buf, count, fmt, value);
		wchar_t digits[12];
		int n = 0;
		for (unsigned v = static_cast<unsigned>(value); n < 11; v /= 10)
		{
			digits[n++] = static_cast<wchar_t>(L'0' + v % 10);
			if (v < 10)
				break;
		}
		const int len = n + (n - 1) / 3;
		if (static_cast<size_t>(len) + 1 > count)
			return orig(buf, count, fmt, value);
		int o = 0;
		for (int i = n - 1; i >= 0; --i)
		{
			buf[o++] = digits[i];
			if (i > 0 && i % 3 == 0)
				buf[o++] = L',';
		}
		buf[o] = 0;
		return o;
	}

	// Create2DParticleSystem config slot (esi): +0x10/+0x14 start_scale, +0x20/+0x24 end_scale, +0x44 material,
	// +0x5c start_color (r, g, b, a bytes). With the WoR HUD up, the star power phrase burst (GuitarEvent_StarSequenceBonus)
	// gets WoR's particle sizes: Star01 0.55 -> 0.25, Star02 0.5 -> 0.125 at half alpha, its cyan Spark01 1.5 -> 0.5
	// (only that one: the gem explosions use Spark01 at other sizes). A mod cannot redefine the script itself.
	// 2.17 (mock_kick_glow_v1, approved): +0x00/+0x04 pos, +0x48 parent id (read from 0x4aaae0: pos 0x7f261953 at
	// 0x4aab5a, parent 0xc2719fb0 at 0x4aabbd, both stored before this hook). The engine draws a 2D particle system at
	// its parent's world position plus its own pos, without the parent's scale; our 3-highway theme scales each gem
	// container's x by K3 (wor_battle, about the highway centre), so the DE's particles in gem_container<p> (the kick
	// hit at (640, 630), note-hit smoke / sparks, drum accents, phrase stars) landed 640 (1 - K3) = 54 units right and
	// 1 / K3 too wide (runs 121532 / 131848: kick spikes centred px ~1363 vs the highway's 1280). A particle system
	// inside a gem container gets pos.x and both scales' x times that container's own Scale.x. The stock DE never
	// scales a gem container's x (get_highway_pos_and_scale: Scale.x 1.0), so this acts only on ours.
	void *g_particle_tramp = nullptr;
	constexpr uint32_t kGemContainers[] = { 0xaa68504c, 0x336101f6, 0x44663160, 0xda02a4c3 };   // gem_containerp1..4
	int g_particle_k_logs = 0;

	float gem_container_kx(uint32_t parent_id)
	{
		void *manager = *reinterpret_cast<void **>(kElementManager);
		if (!manager || !parent_id)
			return 1.0f;
		void *p = reinterpret_cast<FindElementFn>(kFindElement)(manager, nullptr, parent_id);
		for (int depth = 0; p && depth < 16; ++depth, p = *reinterpret_cast<void **>(field(p, kElementParent)))
		{
			const uint32_t id = *reinterpret_cast<uint32_t *>(field(p, kElementId));
			for (uint32_t g : kGemContainers)
				if (id == g)
					return f32(p, kElementScale);
		}
		return 1.0f;
	}

	void __cdecl particle_fix(uint8_t *cfg)
	{
		if (!cfg)
			return;
		float *ss = reinterpret_cast<float *>(cfg + 0x10), *es = reinterpret_cast<float *>(cfg + 0x20);
		const uint32_t mat = *reinterpret_cast<uint32_t *>(cfg + 0x44);
		if (!any_star_bar())
			;
		else if (mat == 0xab62af58 && ss[0] > 0.54f && ss[0] < 0.56f)       // sys_Particle_Star01
			ss[0] = ss[1] = 0.25f;
		else if (mat == 0x49757c01 && ss[0] > 0.49f && ss[0] < 0.51f)       // sys_Particle_Star02
		{
			ss[0] = ss[1] = 0.125f;
			es[0] = es[1] = 0.15f;
			cfg[0x5f] = static_cast<uint8_t>(cfg[0x5f] / 2);
		}
		else if (mat == 0xc5c51fee && ss[0] > 1.49f && ss[0] < 1.51f)       // sys_Particle_Spark01 (burst only)
			ss[0] = ss[1] = 0.5f;
		// 2.17: after the size fixes above (they match the DE's own sizes). 2.17a: NOT behind any_star_bar(): in band
		// mode no tube has a star bar (run 200742: "score box effects: star bar 00000000" for all three), so 2.17's
		// correction never ran. Only our theme scales a gem container's x, so the scale itself is the gate.
		const uint32_t parent_id = *reinterpret_cast<uint32_t *>(cfg + 0x48);
		const float kx = gem_container_kx(parent_id);
		{
			static int diag = 0;
			if (diag < 4)
				++diag, log("particles: created material %08x parent %08x pos %.1f, %.1f (gem container scale x %.3f)", mat,
				            parent_id, reinterpret_cast<float *>(cfg)[0], reinterpret_cast<float *>(cfg)[1], kx);
		}
		if (kx > 0.5f && kx < 1.5f && fabsf(kx - 1.0f) > 1e-3f)
		{
			float *pos = reinterpret_cast<float *>(cfg);
			if (g_particle_k_logs < 6)
			{
				++g_particle_k_logs;
				log("particles: material %08x in gem container %08x scale x %.3f: pos x %.1f -> %.1f, start scale x %.3f -> %.3f",
				    mat, *reinterpret_cast<uint32_t *>(cfg + 0x48), kx, pos[0], pos[0] * kx, ss[0], ss[0] * kx);
			}
			pos[0] *= kx;
			ss[0] *= kx;
			es[0] *= kx;
		}
	}

	__declspec(naked) void particle_hook()
	{
		__asm {
			pushad
			pushfd
			push esi
			call particle_fix
			add esp, 4
			popfd
			popad
			jmp dword ptr [g_particle_tramp]
		}
	}
