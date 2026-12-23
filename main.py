import importlib
import os
import socket
import sys
from pathlib import Path
from nicegui import app, ui

import identitas
from core.layout import REGISTERED_MENUS

# Saat dijalankan sebagai .exe (frozen), jadikan folder tempat exe berada sebagai
# working directory agar data/, assets/, dan output/ dibuat berdampingan exe.
if getattr(sys, "frozen", False):
    os.chdir(os.path.dirname(os.path.abspath(sys.executable)))


def _port_tersedia(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("0.0.0.0", port))
            return True
        except OSError:
            return False


# Port aplikasi: 8081 bila bebas, jika sudah dipakai cari 8082..8099
# (berguna bila pengguna mengeklik .exe dua kali tanpa menutup yang lama)
PORT = next((p for p in range(8081, 8100) if _port_tersedia(p)), None)
if PORT is None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("0.0.0.0", 0))
        PORT = s.getsockname()[1]

# Pastikan folder output tersedia & daftarkan rute statis untuk live preview PDF
Path("output/pdf").mkdir(parents=True, exist_ok=True)
Path("output/excel").mkdir(parents=True, exist_ok=True)
Path("assets").mkdir(parents=True, exist_ok=True)
app.add_static_files("/preview_pdf", "output/pdf")
app.add_static_files("/assets", "assets")


def muat_semua_modul():
    """Memindai folder modules/ secara otomatis (plug-and-play)."""
    REGISTERED_MENUS.clear()

    # Mode .exe: folder modul ikut ter-bundle (data) di folder sementara,
    # pastikan juga bisa diimport oleh interpreter beku.
    if getattr(sys, "frozen", False):
        basis = Path(getattr(sys, "_MEIPASS", "."))
        if str(basis) not in sys.path:
            sys.path.insert(0, str(basis))
    else:
        basis = Path(".")
    modules_dir = basis / "modules"

    for folder in sorted(modules_dir.iterdir()):
        if folder.is_dir() and not folder.name.startswith("_"):
            nama_modul = folder.name

            # 1. Jalankan init_table() jika modul memiliki model.py
            if (folder / "model.py").exists():
                model_mod = importlib.import_module(f"modules.{nama_modul}.model")
                if hasattr(model_mod, "init_table"):
                    model_mod.init_table()

            # 2. Daftarkan rute dan menu jika modul memiliki page.py
            if (folder / "page.py").exists():
                page_mod = importlib.import_module(f"modules.{nama_modul}.page")
                if hasattr(page_mod, "MENU_INFO"):
                    REGISTERED_MENUS.append(page_mod.MENU_INFO)

    # Urutkan menu berdasarkan nilai 'order'
    REGISTERED_MENUS.sort(key=lambda item: item.get("order", 99))


muat_semua_modul()


@ui.page("/")
def halaman_awal():
    # Arahkan ke menu pertama yang tersedia
    if REGISTERED_MENUS:
        ui.navigate.to(REGISTERED_MENUS[0]["route"])
    else:
        ui.label("Belum ada modul aktif.")


if __name__ == "__main__":
    # Cegah proses anak (multiprocessing spawn / reload / re-exec) menyalakan
    # server KEDUA — kalau tidak, aplikasi cascade ke banyak port saat
    # dihentikan. Penanda diwarisi lewat environment dari proses induk.
    if os.environ.get("SISTEM_RT_SERVER") == "1":
        pass  # proses anak: biarkan selesai tanpa menjalankan server
    else:
        os.environ["SISTEM_RT_SERVER"] = "1"
        ui.run(title=identitas.NAMA_APLIKASI, port=PORT, reload=False, show=True)
