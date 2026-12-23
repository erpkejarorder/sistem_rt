@echo off
setlocal
cd /d "%~dp0"
title Build Sistem RT - Windows EXE

echo ============================================
echo    BUILD SISTEM RT  -^>  SistemRT.exe
echo ============================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python tidak ditemukan di komputer ini.
    echo         Install dulu dari https://www.python.org/downloads/
    echo         dan CENTANG "Add Python to PATH" saat instalasi.
    echo.
    pause
    exit /b 1
)

if exist ".venv-build" goto :deps
echo [1/4] Membuat virtual environment...
python -m venv .venv-build
if errorlevel 1 goto :gagal
goto :deps_ok

:deps
echo [1/4] Virtual environment sudah ada, dipakai ulang.

:deps_ok
echo [2/4] Install dependensi + PyInstaller...
call ".venv-build\Scripts\activate.bat"
if errorlevel 1 goto :gagal
python -m pip install --upgrade pip --quiet
if errorlevel 1 goto :gagal
pip install --quiet -r requirements.txt pyinstaller
if errorlevel 1 goto :gagal

echo [3/4] Menyusun SistemRT.exe (butuh beberapa menit, harap tunggu)...
pyinstaller --clean --noconfirm sistem_rt.spec
if errorlevel 1 goto :gagal

echo [4/4] Selesai.
echo.
echo ============================================
echo   HASIL: dist\SistemRT.exe
echo.
echo   Cara pakai pengguna:
echo     1. Salin SistemRT.exe ke folder mana pun
echo     2. Klik 2x SistemRT.exe
echo     3. Browser terbuka otomatis - dashboard siap
echo ============================================
echo.
pause
exit /b 0

:gagal
echo.
echo ============================================
echo   [ERROR] Build gagal. Lihat pesan error di atas.
echo ============================================
pause
exit /b 1
