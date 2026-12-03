// globals, the log file, crash filter, gameplay marker (WOR_DEV).
// Part of wor_hud_fixes.cpp (unity build): included inside its anonymous namespace, in this order; not a
// separate translation unit, so it sees everything the parts before it define.
	SetLightsFn g_original = nullptr;
	FILE *g_log = nullptr;

	void log(const char *fmt, ...)
	{
		if (!g_log)
			return;
		va_list ap;
		va_start(ap, fmt);
		vfprintf(g_log, fmt, ap);
		va_end(ap);
		fputc('\n', g_log);
		fflush(g_log);
	}

	// 1.83-1.93 tried to keep the DE's Logs\debug.txt past a crash (a copy at exit, then a mirror thread every 100 ms);
	// both failed: the game ends itself without DLL_PROCESS_DETACH and keeps debug.txt locked against reading while it
	// runs (10-30). 1.94 dropped the mirror; after a crash the user sends debug.txt before relaunching.
	LPTOP_LEVEL_EXCEPTION_FILTER g_prev_filter = nullptr;

	LONG WINAPI crash_filter(EXCEPTION_POINTERS *ep)
	{
		const EXCEPTION_RECORD *r = ep ? ep->ExceptionRecord : nullptr;
		log("crash: exception %08lx at %p", r ? r->ExceptionCode : 0, r ? r->ExceptionAddress : nullptr);
		return g_prev_filter ? g_prev_filter(ep) : EXCEPTION_CONTINUE_SEARCH;
	}

	// at boot and again at the first gameplay frame: the DE or a crash reporter may set its own filter in between
	void watch_crashes()
	{
		LPTOP_LEVEL_EXCEPTION_FILTER prev = SetUnhandledExceptionFilter(&crash_filter);
		if (prev != &crash_filter)
			g_prev_filter = prev;
	}

	// dev builds (build.bat dev): wor_hud_gameplay.flag next to the exe when gameplay starts; tests/capture_band.py times
	// its frames from it
	void gameplay_marker(const char *why)
	{
#ifdef WOR_DEV
		FILE *f = nullptr;
		if (fopen_s(&f, "wor_hud_gameplay.flag", "w") == 0 && f)
			fclose(f);
		log("gameplay marker: %s", why);
#else
		(void)why;
#endif
	}
