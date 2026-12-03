// engine addresses, patch-site table, engine function types.
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	// ---- GHWT_Definitive.exe addresses (image base 0x400000, PE timestamp 0x562b029a)
	constexpr uintptr_t kSetLights = 0x476590;       // void __thiscall set_lights(widget, int streak)
	constexpr uintptr_t kPlayerInfo = 0xc0c770;      // object for the multiplier query
	constexpr uintptr_t kStarPower = 0xc0d77c;       // object for the star power query
	constexpr uintptr_t kGetMultiplier = 0x42be60;   // int __thiscall (obj, player index, 1)    (DE thunk)
	constexpr uintptr_t kIsStarPower = 0x4649d0;     // bool __thiscall (obj, player index)      (DE thunk)
	constexpr uintptr_t kSetTexture = 0x59e6d0;      // void __thiscall (element, texture checksum)
	constexpr uintptr_t kHalf = 0xa0f028;            // double 0.5 (marks -> lights)
	constexpr uintptr_t kSpCall1 = 0x4786f5;         // call SetTexture(stock SP fill name) in the SP tube update
	constexpr uintptr_t kSpCall2 = 0x47877f;
	constexpr size_t kElementTexture = 0x214;        // sprite element: texture checksum
	constexpr uintptr_t kUnloadFont = 0x6403b0;      // cdecl (font checksum)
	constexpr uintptr_t kScoreFmtPush = 0x476505;    // push L"%d" (seinttostring widget update, 0x4764c0)
	constexpr uintptr_t kScoreFmtCall = 0x476511;    // call _snwprintf(buf, 10, L"%d", value) (0x4e5a80)
	constexpr uintptr_t kSnwprintf = 0x4e5a80;
	constexpr uintptr_t kParticleRead = 0x4aad13;    // Create2DParticleSystem (0x4aaae0): start/end scale just stored
	constexpr uintptr_t kLoadFont = 0x640930;        // cdecl (checksum, data, 0, size, flags, b, b) -> font
	constexpr uintptr_t kAddLoopStart = 0x64072f;    // imm32 of mov eax, <table start> in the font-add loop
	constexpr uintptr_t kAddLoopEnd = 0x640743;      // imm32 of cmp eax, <table end>
	constexpr uintptr_t kUnloadStarts[] = { 0x6403c9, 0x640417, 0x64041e };   // table start in the unload function
	constexpr uintptr_t kUnloadEnd = 0x6403dc;       // imm32 of cmp ecx, <table end>
	constexpr uint32_t kFontTable = 0xeecd60;        // original table (32 entries of 0x1c bytes)
	constexpr uint32_t kFontEntry = 0x1c;
	constexpr uintptr_t kTubeUpdate = 0x478630;      // void __thiscall (widget, value*, event*)
	constexpr uintptr_t kVocalTick = 0x474390;       // void __thiscall (vocal player): per update (vtable), sets the phrase
	                                                 // window and runs the tick counters (0x473c60 / 0x4727d0 / 0x4725f0)
	constexpr uintptr_t kSetRgba = 0x5a1af0;         // void __thiscall (element, rgba, int now)
	constexpr uintptr_t kSetPos = 0x5a0fd0;          // void __thiscall (element, x, y, int)
	constexpr uintptr_t kSetScale = 0x5a17e0;        // void __thiscall (element, x, y, int, int)
	constexpr uintptr_t kSetDims = 0x5a1290;         // void __thiscall (element, w, h, int) (0x5a14e0 is SetJust)
	constexpr size_t kElementParent = 0x64;
	constexpr uint32_t kRefreshEvent = 0x8683400c;   // tube update event that only refreshes textures
	constexpr uintptr_t kElementUpdate = 0x5a2dd0;   // void __thiscall (element): per-frame update, recurses into children
	constexpr size_t kElementPos = 0xa8;             // float x, y (the position the desc gives, in the parent)
	constexpr size_t kElementScale = 0xc0;           // float x, y
	constexpr size_t kElementDims = 0x1bc;           // float w, h
	constexpr size_t kElementRot = 0xd0;             // float, radians (SetRot 0x5a1970 takes degrees)
	constexpr size_t kElementRotTarget = 0x114;      // float, radians: what the per-frame tween moves +0xd0 to
	constexpr size_t kElementZ = 0x1c8;              // float z_priority
	constexpr size_t kElementPosTarget = 0xec;       // float x, y: where a move (morph) goes (start at 0x130)
	constexpr size_t kElementScaleTarget = 0x10c;    // float x, y: the scale a morph goes to
	constexpr uintptr_t kModeFlag = 0xc0d40e;        // byte: game mode flag 0x8ef82384 (picks the battle needle swing)
	constexpr uintptr_t kNeedleSwing = 0xa11860;     // float 74, 42: battle needle swing (flag / 1 player, else)
	constexpr size_t kElementAlpha = 0x94;           // float alpha (tween target at +0x44 = 0xd8)
	constexpr size_t kElementFirstChild = 0x70;
	constexpr size_t kElementNextSibling = 0x7c;
	constexpr size_t kElementId = 0x2c;              // element id checksum (the constructor sets 0xdeadbeef)
	constexpr uint32_t kHudRoot = 0x39155705;        // hud_root
	constexpr uintptr_t kSetParent = 0x5a0240;       // void __thiscall (element, parent id): 0 = root; a missing parent crashes
	constexpr uint32_t kRootWindow = 0x56a1eae3;     // root_window
	constexpr uintptr_t kElementManager = 0xd62eb8;  // [ ] -> the element manager the id lookups use
	constexpr uintptr_t kFindElement = 0x477c90;     // void *__thiscall (manager, id): 0 when no element has that id

	struct Site { uintptr_t addr; uint8_t bytes[16]; size_t len; const char *what; };
	const Site kSites[] = {
		{ kSetLights, { 0x53, 0x55, 0x56, 0x8B, 0xF1, 0x8B, 0x46, 0x0C, 0x8B, 0x0D, 0x70, 0xC7, 0xC0, 0x00 }, 14, "set_lights prologue" },
		{ 0x47659f, { 0x8B, 0x3D, 0x7C, 0xD7, 0xC0, 0x00 }, 6, "set_lights star power object" },
		{ 0x4765ae, { 0xE8 }, 1, "set_lights multiplier call" },
		{ kGetMultiplier, { 0xFF, 0x25, 0xC4, 0x21, 0xB6, 0x01 }, 6, "multiplier thunk" },
		{ kIsStarPower, { 0xFF, 0x25, 0xD8, 0x3C, 0xB6, 0x01 }, 6, "star power thunk" },
		{ kSetTexture, { 0x6A, 0xFF, 0x68, 0x83, 0xDA, 0x96, 0x00 }, 7, "SetTexture prologue" },
		{ 0x4766e0, { 0xE8 }, 1, "set_lights SetTexture call" },
		{ kSpCall1, { 0xE8 }, 1, "SP tube SetTexture call (1)" },
		{ kSpCall2, { 0xE8 }, 1, "SP tube SetTexture call (2)" },
		{ kUnloadFont, { 0x51, 0x57, 0x8B, 0x7C, 0x24, 0x0C, 0x6A, 0x00, 0x57, 0xE8 }, 10, "font unload prologue" },
		{ kLoadFont, { 0x57, 0x8B, 0x7C, 0x24, 0x08, 0x6A, 0x00, 0x57, 0xE8 }, 9, "font load prologue" },
		{ kParticleRead, { 0x8D, 0x56, 0x74, 0xB8, 0x9B, 0x05, 0x1B, 0x16 }, 8, "2D particle config (after scales)" },
		{ 0x4aad3c, { 0xB8, 0x2D, 0xC9, 0x43, 0xE2 }, 5, "2D particle config (emit params)" },
		{ kScoreFmtPush, { 0x68, 0x24, 0x0B, 0xA1, 0x00 }, 5, "score text format push" },
		{ kScoreFmtCall, { 0xE8 }, 1, "score text snwprintf call" },
		{ kAddLoopStart - 1, { 0xB8 }, 1, "font add loop start" },
		{ kAddLoopEnd - 1, { 0x3D }, 1, "font add loop end" },
		{ 0x6403c8, { 0xB9 }, 1, "font unload loop start" },
		{ 0x6403da, { 0x81, 0xF9 }, 2, "font unload loop end" },
		{ 0x640414, { 0x8B, 0x14, 0x8D }, 3, "font unload slot read" },
		{ 0x64041b, { 0x8D, 0x34, 0x8D }, 3, "font unload slot address" },
		{ kTubeUpdate, { 0x51, 0x53, 0x56, 0x8B, 0xF1, 0x80, 0x7E, 0x28, 0x00 }, 9, "SP tube update prologue" },
		{ kVocalTick, { 0x64, 0xA1, 0x00, 0x00, 0x00, 0x00, 0x6A, 0xFF, 0x68, 0x58, 0x5C, 0x96, 0x00 }, 13, "vocal update prologue" },
		{ 0x4743f0, { 0x89, 0x86, 0xF4, 0xC7, 0x00, 0x00 }, 6, "vocal update: now store" },
		{ 0x472898, { 0x83, 0x86, 0x0C, 0xC8, 0x00, 0x00, 0x01 }, 7, "vocal phrase tick: note ticks counter" },
		{ 0x4735cd, { 0x8B, 0x8F, 0x08, 0xC8, 0x00, 0x00 }, 6, "vocal phrase end: hit ticks read" },
		{ kSetRgba, { 0x53, 0x8B, 0x5C, 0x24, 0x08, 0x56, 0x8B, 0xF1, 0x8B, 0x86, 0x18, 0x01, 0x00, 0x00 }, 14, "SetRGBA prologue" },
		{ 0x4786ff, { 0x8B, 0x4E, 0x1C }, 3, "SP tube segment vector" },
		{ kSetPos, { 0x56, 0x8B, 0xF1, 0xF3, 0x0F, 0x10, 0x86, 0xEC, 0x00, 0x00, 0x00 }, 11, "SetPos prologue" },
		{ kSetScale, { 0x56, 0x8B, 0xF1, 0xF3, 0x0F, 0x10, 0x86, 0x04, 0x01, 0x00, 0x00 }, 11, "SetScale prologue" },
		{ kSetDims, { 0x56, 0x8B, 0xF1, 0xF3, 0x0F, 0x10, 0x86, 0xBC, 0x01, 0x00, 0x00 }, 11, "SetDims prologue" },
		{ kElementUpdate, { 0x56, 0x8B, 0xF1, 0x8B, 0x46, 0x08, 0x83, 0x46, 0x54, 0x01 }, 10, "element update prologue" },
		{ 0x5a2e6e, { 0x8B, 0x7E, 0x70 }, 3, "element update first child" },
		{ 0x5a2e87, { 0x8B, 0x7F, 0x7C }, 3, "element update next sibling" },
		{ kSetParent, { 0x64, 0xA1, 0x00, 0x00, 0x00, 0x00, 0x6A, 0xFF, 0x68, 0x24, 0xDB, 0x96, 0x00 }, 13, "SetParent prologue" },
		{ 0x5a02ce, { 0x8B, 0x81, 0xD4, 0x01, 0x00, 0x00 }, 6, "SetParent parent read" },
		{ 0x517eec, { 0x8B, 0x0D, 0xB8, 0x2E, 0xD6, 0x00 }, 6, "element lookup manager" },
		{ kFindElement, { 0x53, 0x56, 0x8B, 0xD9, 0x8B, 0x73, 0x08 }, 7, "element lookup by id" },
		{ 0x44029d, { 0xA2, 0x0E, 0xD4, 0xC0, 0x00 }, 5, "game mode flag store" },
		{ kNeedleSwing, { 0x00, 0x00, 0x94, 0x42, 0x00, 0x00, 0x28, 0x42 }, 8, "battle needle swing (74, 42)" },
		{ 0x465bd1, { 0xF3, 0x0F, 0x10, 0x1D, 0x64, 0x18, 0xA1, 0x00 }, 8, "battle needle: swing 42 read" },
	};

	// thiscall functions called through fastcall pointers (ecx = this, edx unused, callee cleans the stack)
	using GetMultiplierFn = int(__fastcall *)(void *self, void *edx, int player, int one);
	using IsStarPowerFn = bool(__fastcall *)(void *self, void *edx, int player);
	using SetTextureFn = void(__fastcall *)(void *element, void *edx, uint32_t texture);
	using SetLightsFn = void(__fastcall *)(void *widget, void *edx, int streak);
