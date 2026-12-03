// the SetTexture hook (multiplayer icons and texture swaps).
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	// ---- 1.35, no instrument icon on the highway (tools/wor_mp.py): HUD_attach_widget_player_multiplier puts
	// higway_icon_* (sic) into the x1 slot of the multiplier textures in band scoring, after reading the theme's arrays.
	// When the target element is one of our multiplier badges (it shows one of this theme's multiplier textures), our
	// x1 badge is set instead. Other themes' badges never show our textures, so they keep the icon.
	SetTextureFn g_set_texture = nullptr;
	int g_icon_swaps = 0;

	void __fastcall set_texture_hook(void *element, void *edx, uint32_t texture)
	{
		if (element)
		{
			// the versus meter's multiplier: the DE's script writes its stock nixie names; on our badges, ours
			for (const auto &n : kNixieMap)
			{
				if (n[0] != texture)
					continue;
				const uint32_t current = texture_of(element);
				for (uint32_t m : kOurMult)
					if (m == current)
					{
						texture = n[1];
						break;
					}
				break;
			}
			// 1.39: the DE writes its stock light names on a meter outside set_lights (the empty state at song start:
			// user test 2026-10-22, wrong lights until the first note): on our lights, ours (x1 set, same state)
			for (const auto &sl : kStockLights)
				if (sl[0] == texture)
				{
					if (is_ours(texture_of(element)) || in_our_mult(element))
						texture = kLights[0][sl[1]];
					break;
				}
			// 1.40: the band bulb appears (blank -> a bulb texture): grow it out of the score group; 1.57: and on every
			// multiplier change (bulb -> another bulb; the x1 bulb is shown now, user 2026-10-26)
			// 1.96: a bulb going blank hides first (the reverse popup); the bulb texture stays until it is out of sight.
			// 1.97 (band run 070351, 30 fps video with --bulb-cycle: each change dropped the old bulb from full to nothing in
			// one frame, then the new one grew out): a bulb changing to ANOTHER bulb hides the same way, and the new bulb
			// grows out once the old one is out of sight (bulb_frame)
			if (texture_of(element) != texture && !g_bulb_blanking)
			{
				bool is_bulb = false, to_bulb = texture == kBlankTex;
				for (uint32_t b : kBandBulb)
					is_bulb |= b == texture_of(element), to_bulb |= b == texture;
				if (is_bulb && to_bulb)
				{
					Grow *hiding = nullptr;
					for (Grow &g : g_grow)
						if (g.e == element && g.out && g.t0 > 0.0)
							hiding = &g;
					if (!hiding)
					{
						bulb_grow(element, true);
						for (Grow &g : g_grow)
							if (g.e == element)
								hiding = &g;
					}
					if (hiding)
						hiding->next = texture;
					texture = texture_of(element);
				}
			}
			if (texture_of(element) != texture)
			{
				bool from_bulb = texture_of(element) == kBlankTex;
				for (uint32_t b : kBandBulb)
					from_bulb |= b == texture_of(element);
				if (from_bulb)
					for (uint32_t b : kBandBulb)
						if (b == texture)
						{
							bulb_grow(element);
							break;
						}
			}
			// 1.36: the versus bars show the multiplier as text ("x1"): the same DE names, our text textures there
			for (const auto &n : kVsNixieMap)
			{
				if (n[0] != texture)
					continue;
				const uint32_t current = texture_of(element);
				for (uint32_t m : kVsMult)
					if (m == current)
					{
						texture = n[1];
						break;
					}
				break;
			}
			for (uint32_t icon : kHighwayIcons)
			{
				if (icon != texture)
					continue;
				// 1.93 (user 2026-11-07: "vocals must NOT show the vocal icon in the streak meter"): in band scoring the
				// vocalist's x1 is higway_icon_mic; on our vocal panel's "xN" box (one of its own textures), its x1 image
				bool vocal_box = false;
				for (uint32_t m : kVMultTex)
					vocal_box |= m == texture_of(element);
				if (vocal_box)
				{
					texture = kVMultTex[0];
					if (g_icon_swaps++ < 6)
						log("multiplier: highway icon %08x on the vocal panel replaced by its x1", icon);
					break;
				}
				const uint32_t current = is_our_badge(element) ? kOurMult[0] : texture_of(element);
				for (uint32_t m : kOurMult)
				{
					if (m == current)
					{
						texture = kOurMult[0];
						if (g_icon_swaps++ < 4)
							log("multiplier: highway instrument icon %08x replaced by the x1 badge", icon);
						break;
					}
				}
				break;
			}
		}
		g_set_texture(element, edx, texture);
	}
