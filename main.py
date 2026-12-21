import importlib
from pathlib import Path
from nicegui import app, ui
from core.layout import REGISTERED_MENUS

# Pastikan folder output tersedia & daftarkan rute statis untuk live preview PDF
Path("output/pdf").mkdir(parents=True, exist_ok=True)
Path("output/excel").mkdir(parents=True, exist_ok=True)
Path("assets").mkdir(parents=True, exist_ok=True)
app.add_static_files("/preview_pdf", "output/pdf")
app.add_static_files("/assets", "assets")


def muat_semua_modul():
    """Memindai folder modules/ secara otomatis (plug-and-play)."""
    REGISTERED_MENUS.clear()
    modules_dir = Path("modules")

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


if __name__ in {"__main__", "__mp_main__"}:
    ui.run(title="Sistem Administrasi RT", port=8081, reload=False)
