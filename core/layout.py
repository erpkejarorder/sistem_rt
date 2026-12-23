from contextlib import contextmanager
from nicegui import ui

import identitas

# Daftar menu akan diisi otomatis oleh main.py saat startup
REGISTERED_MENUS: list[dict] = []


@contextmanager
def frame_aplikasi(judul_halaman: str):
    """Kerangka utama tampilan aplikasi (Header + Sidebar + Area Konten)."""
    ui.colors(primary="#1E40AF", secondary="#0F766E", accent="#D97706")

    # Header Atas
    with ui.header().classes("items-center justify-between bg-primary text-white shadow-md px-6"):
        with ui.row().classes("items-center gap-3"):
            ui.button(on_click=lambda: left_drawer.toggle(), icon="menu").props("flat color=white")
            ui.icon("account_balance", size="28px")
            ui.label(identitas.NAMA_APLIKASI).classes("text-lg font-bold tracking-wide")

        ui.label(judul_halaman).classes("text-sm font-medium bg-blue-900 px-3 py-1 rounded")

    # Sidebar Kiri (Otomatis membaca modul dari REGISTERED_MENUS)
    with ui.left_drawer(value=True).classes("bg-slate-50 border-r border-slate-200 p-4") as left_drawer:
        ui.label("MENU UTAMA").classes("text-xs font-bold text-slate-400 mb-2 px-2")

        with ui.column().classes("w-full gap-1"):
            for menu in REGISTERED_MENUS:
                with ui.button(
                    on_click=lambda r=menu["route"]: ui.navigate.to(r)
                ).props("flat align=left").classes("w-full text-slate-700 hover:bg-blue-100 rounded-lg px-3 py-2"):
                    with ui.row().classes("items-center gap-3"):
                        ui.icon(menu.get("icon", "folder"), size="20px").classes("text-primary")
                        ui.label(menu["label"]).classes("font-medium text-sm")

        ui.space()
        ui.separator()
        ui.label("Versi 1.0 • Offline SQLite").classes("text-xs text-slate-400 text-center w-full pt-2")

    # Area Konten Utama
    with ui.column().classes("w-full max-w-7xl mx-auto p-6 gap-4"):
        yield
