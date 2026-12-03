// vocals: star power state, note textures, note / fill records.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	// ---- 1.58 vocals (tools/wor_vocals.py, mock docs/mocks/mock_vocals_v5.jpg)
	// WoR_HUD_vocal_sp: a QB integer the star power wrappers set while the vocalist is in star power (symbol value +0xc)
	bool vocal_sp()
	{
		const uint8_t *e = find_symbol(kVocalSpFlag);
		return e && *reinterpret_cast<const int32_t *>(e + 0xc) != 0;
	}

	// a texture change sizes a sprite to the new texture: keep its dims
	void set_texture_keep_dims(void *e, uint32_t t)
	{
		const float w = f32(e, kElementDims), h = f32(e, kElementDims + 4);
		set_texture(e, t);
		if (f32(e, kElementDims) != w || f32(e, kElementDims + 4) != h)
			reinterpret_cast<SetDimsFn>(kSetDims)(e, nullptr, w, h, 0);
	}

	// width on screen: dims x the x scales of the element and its ancestors
	float screen_width(void *e)
	{
		float w = f32(e, kElementDims);
		int depth = 0;
		for (void *p = e; p && depth < 16; ++depth, p = *reinterpret_cast<void **>(field(p, kElementParent)))
			w *= f32(p, kElementScale);
		return fabsf(w);
	}

	// notes: the DE stretches one texture along each note, so the ends are in the texture: one per length band
	// 1.61: every distinct width and colour (SetRGBA 0x5a1af0: target r,g,b,a bytes at +0x118) is logged, up to 24 of
	// each: 1.58-1.60 logged only the first 6 notes (all 50.4 wide), and the star power phrase notes' colour is unknown
	constexpr size_t kElementRgbaTarget = 0x118;
	float g_vnote_w[24] = {};
	uint32_t g_vnote_rgba[24] = {};
	int g_vnote_nw = 0, g_vnote_nc = 0;

	void vnote_remember(void *e);
	bool note_root(void *n, float &left, float &w, float &cy, float *h = nullptr);

	// 1.94 (band run 062219, raw dumps of 48 notes): slides (the slanted links between pitches) are SHEARED, not rotated:
	// +0xd0 is 0 on every note, the shear sits at +0xbc (target +0x100, start +0x144), -0.13..-0.27 on the 5 slides
	// dumped, 0 on the other 43. A flat fill can't stay inside a slanted box, so sheared notes get none.
	constexpr size_t kElementShear = 0xbc;
	bool is_slide(void *n)
	{
		return fabsf(f32(n, kElementRot)) > 0.01f || fabsf(f32(n, kElementShear)) > 1e-3f ||
		       fabsf(f32(n, kElementShear + 0x44)) > 1e-3f;
	}

	void vocal_note(void *e, uint32_t tex)
	{
		const float w = screen_width(e);
		constexpr int n = sizeof(kVNote) / sizeof(kVNote[0]);
		int band = 0;
		while (band + 1 < n && w >= kVNoteBand[band + 1])
			++band;
		const uint32_t rgba = *reinterpret_cast<uint32_t *>(field(e, kElementRgbaTarget));
		bool seen = false;
		for (int i = 0; i < g_vnote_nw && !seen; ++i)
			seen = fabsf(g_vnote_w[i] - w) < 0.5f;
		if (!seen && g_vnote_nw < 24)
		{
			g_vnote_w[g_vnote_nw++] = w;
			log("vocal note: dims %.1f x %.1f, scale %.3f, on screen %.1f wide -> band %d", f32(e, kElementDims),
			    f32(e, kElementDims + 4), f32(e, kElementScale), w, band);
		}
		seen = false;
		for (int i = 0; i < g_vnote_nc && !seen; ++i)
			seen = g_vnote_rgba[i] == rgba;
		if (!seen && g_vnote_nc < 24)
		{
			g_vnote_rgba[g_vnote_nc++] = rgba;
			log("vocal note colour: %d %d %d %d (texture %08x)", rgba & 0xff, (rgba >> 8) & 0xff, (rgba >> 16) & 0xff, rgba >> 24, tex);
		}
		if (kVNote[band] != tex)
			set_texture_keep_dims(e, kVNote[band]);
		vnote_remember(e);
	}

	// 1.92 (user 2026-11-06: "rectangles still not being filled where they're hit, maybe we need a separate logic"):
	// the engine's paint never grows (1.91 logs: its stretch sprite stays 0 wide) and isn't in the notes' places, so
	// it only serves as the hit signal: each sung segment is one WoR_HUD_vocal_create_paint container, its sprite at
	// full alpha for a hit (paint_hit), 0 otherwise; the newest segment is the singer's state now. The engine's paint
	// is hidden. While on pitch, the note crossing the now line (the paint's x, kNowX in the notes' container) gets
	// its hit stretch extended frame by frame (note-relative, so it rides along); the pool sprites (WoR_HUD_vfill in
	// note_scale) are laid over those stretches. Notes have a NEGATIVE width (their x is the right end).
	struct VNoteRec
	{
		void *e, *parent;
		double t;
		float left;             // 1.94: its left end in the root last frame (for the scroll per frame)
	};
	VNoteRec g_vnotes[128] = {};
	int g_vnote_next = 0, g_vnote_geo_logs = 0;

	struct VFill
	{
		void *note;             // the note element
		float u0, u1;           // stretch from the note's left end (canvas units)
		bool sp;                // star power colour
		double last;            // last extended (0 = free)
		float lastx;            // the note's left end last frame (notes only move left: a jump right = a reused element)
	};
	constexpr int kFills = 24;   // = wor_vocals.FILL_POOL
	VFill g_fills[kFills] = {};
	void *g_fill_sprite[kFills] = {};
	void *g_vpaint_seen[64] = {};
	int g_vpaint_next = 0, g_vfill_logs = 0;
	bool g_vhit = false;
	bool g_vsung_line = false;   // 2.01: the moment now at the line was sung (vocal_fill_tick, one engine lead back)
	double g_vhit_seen = 0.0, g_vtick = 0.0;
	void *g_vscale = nullptr;
	float g_now_x = 10.0f;

	bool vocal_counts(uint32_t &hits, uint32_t &ticks);   // the phrase counters (defined with the phrase tracker)
	int32_t vocal_i32(size_t off);                         // a field of the vocal player (0 when none)

	// 1.94: the notes draw behind the positions we read. Band run 045835 (no correction): every fill sat 8 px = 5.3 units
	// left of its note; band run 065517 (corrected by one frame's scroll, ~2 units at the run's frame rate): still 5 px
	// left (fill 750..783 on the box 750..793, its right wall 788). The lag is ~5.3 units at the 286 units/s scroll
	// (note 15024340: 112.5 -> -44.1 in 0.547 s) = 18.5 ms, not one frame: the fill uses the note's position that long ago
	constexpr float kVNoteLag = 0.020f;
	constexpr float kVEngineLead = 118.0f;   // 1.97: root units the engine's scoring "now" runs right of our line (see the fill)
