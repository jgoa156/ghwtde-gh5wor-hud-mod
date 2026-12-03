@echo off
rem Builds build\wor_hud_fixes.asi (x86, static CRT). Needs Visual Studio 2022+ with the C++ x86 tools.
rem   build.bat       release (what ships)
rem   build.bat dev   + the test harness (WOR_DEV: boot into [AutoLaunch], gameplay marker for tests\capture_band.py)
setlocal
set ROOT=%~dp0
set DEFS=/DNOMINMAX
if /i "%~1"=="dev" set DEFS=%DEFS% /DWOR_DEV
set VSWHERE=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe
set PATH=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer;%PATH%
for /f "usebackq delims=" %%i in (`"%VSWHERE%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set VS=%%i
if not defined VS (echo No Visual Studio with C++ tools found & exit /b 1)
call "%VS%\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
if not exist "%ROOT%build" mkdir "%ROOT%build"
cl /nologo /std:c++17 /O2 /MT /EHsc /W4 /LD %DEFS% "%ROOT%src\wor_hud_fixes.cpp" /Fo"%ROOT%build\\" /Fe"%ROOT%build\wor_hud_fixes.asi" /link /NOLOGO
exit /b %errorlevel%
