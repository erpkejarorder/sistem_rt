# -*- mode: python ; coding: utf-8 -*-
"""Spesifikasi PyInstaller untuk membangun SistemRT.exe (Windows).

Dijalankan oleh:
  - build_exe.bat            (di PC Windows pengembang/penyedia)
  - GitHub Actions workflow  (otomatis, hasilnya bisa diunduh sebagai artefak)

Hasil: dist/SistemRT.exe — satu file, pengguna tinggal klik,
browser terbuka otomatis ke dashboard aplikasi.
"""

import glob
import os
import sys
import sysconfig

datas, binaries, hiddenimports = [], [], []

# Folder modules/ & core/ ikut ter-bundle sebagai file agar auto-discovery
# modul (pemindaian model.py/page.py) dan import dinamis tetap berfungsi di .exe
datas.append((os.path.join(SPECPATH, "modules"), "modules"))
datas.append((os.path.join(SPECPATH, "core"), "core"))

# ---------------------------------------------------------------------------
# (Opsional) Validasi build di Linux dengan interpreter khusus: beberapa modul
# C "builtin" pada interpreter sistem tidak bisa diekstrak oleh PyInstaller,
# maka dari itu isi PYI_EXTRA_BINARIES (dipisah os.pathsep) dengan pola path
# .so modul tersebut. Di Windows biasanya tidak dipakai (otomatis kosong).
# ---------------------------------------------------------------------------
_dynload_sistem = os.path.join(sysconfig.get_paths()["stdlib"], "lib-dynload")
_sudah_ada = (
    set(os.listdir(_dynload_sistem)) if os.path.isdir(_dynload_sistem) else set()
)
for _pola in filter(None, os.environ.get("PYI_EXTRA_BINARIES", "").split(os.pathsep)):
    for _file in glob.glob(_pola):
        if os.path.basename(_file) not in _sudah_ada:
            binaries.append((_file, "."))
# ---------------------------------------------------------------------------

# Kumpulkan file statis & seluruh submodule paket yang dibutuhkan NiceGUI
for paket in ("nicegui", "uvicorn", "multipart", "python_multipart"):
    try:
        from PyInstaller.utils.hooks import collect_all

        d, b, h = collect_all(paket)
        datas += d
        binaries += b
        hiddenimports += h
    except Exception:  # paket tidak terpasang / nama berbeda -> lewati
        pass

# Semua submodule core/ & modules/ dimasukkan eksplisit: kode ini dimuat
# lewat auto-discovery (importlib dinamis) sehingga PyInstaller tidak bisa
# melacaknya sendiri — tanpa ini dependensinya (sqlite3, openpyxl, dll) hilang.
# Dijalankan manual via os.walk karena cwd belum tentu ada di sys.path saat
# build (entry point pyinstaller), sehingga collect_submodules by-name bisa
# gagal menemukan paket.
def _daftar_modul(akar: str) -> list:
    hasil, base = [], os.path.join(SPECPATH, akar)
    for path, _, files in os.walk(base):
        rel = os.path.relpath(path, SPECPATH).replace(os.sep, ".")
        hasil.append(rel)
        for nama_file in sorted(files):
            if nama_file.endswith(".py") and nama_file != "__init__.py":
                hasil.append(rel + "." + nama_file[:-3])
    return hasil


hiddenimports += _daftar_modul("modules")
hiddenimports += _daftar_modul("core")

# Submodule uvicorn yang sering terlewat saat dibundel
hiddenimports += [
    "uvicorn.logging",
    "uvicorn.loops.auto",
    "uvicorn.loops.asyncio",
    "uvicorn.protocols.http.auto",
    "uvicorn.protocols.http.httptools_impl",
    "uvicorn.protocols.websockets.auto",
    "uvicorn.protocols.websockets.websockets_impl",
    "uvicorn.lifespan.on",
    "uvicorn.lifespan.off",
    "multipart",
    "python_multipart",
]

a = Analysis(
    ["main.py"],
    pathex=[SPECPATH],  # modul proyek (modules/, core/) tetap terlacak saat analisis
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="SistemRT",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    runtime_tmpdir=None,
    console=False,  # tanpa jendela konsol: langsung buka browser
    disable_windowed_traceback=False,
    icon="assets/icon.ico",
)
