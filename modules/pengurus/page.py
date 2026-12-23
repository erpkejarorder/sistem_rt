"""Halaman antarmuka modul Struktur Pengurus RT."""

from nicegui import ui

from core.layout import frame_aplikasi
from modules.pengurus import model

MENU_INFO = {
    "label": "Struktur Pengurus",
    "icon": "groups",
    "route": "/pengurus",
    "order": 4,
}


@ui.page("/pengurus")
def halaman_pengurus():
    with frame_aplikasi("Struktur Pengurus RT"):
        ui.label(
            "Susunan pengurus Rukun Tetangga:4 jabatan inti dan seksi-seksi."
        ).classes("text-sm text-slate-500 mb-4")

        # ----------------------------------------------------------4 kartu inti
        kotak_inti = ui.row().classes("w-full gap-4 flex-wrap")

        def muat_inti():
            kotak_inti.clear()
            data = model.pengurus_inti()
            with kotak_inti:
                for kode, label in model.LABEL_JABATAN.items():
                    nilai = data.get(kode) or "-"
                    utama = kode == "ketua"
                    with ui.card().classes(
                        "flex-1 min-w-56 p-4 "
                        + ("border-l-4 border-primary bg-blue-50" if utama else "border-l-4 border-slate-300")
                    ):
                        ui.label(label.upper()).classes(
                            "text-xs font-bold " + ("text-primary" if utama else "text-slate-500")
                        )
                        ui.label(nilai).classes("text-lg font-bold")
                        if model.terkunci(kode):
                            ui.label("Terkunci oleh build aplikasi").classes(
                                "text-xs text-amber-600"
                            )
                        else:
                            ui.button(
                                "Ubah", icon="edit", on_click=lambda k=kode: dialog_pengurus(k)
                            ).props("outline dense size=sm")

        # ------------------------------------------------------- dialog ubah nama
        def dialog_pengurus(jabatan: str):
            label = model.LABEL_JABATAN[jabatan]
            with ui.dialog() as d, ui.card().classes("w-96"):
                ui.label(f"Ubah {label}").classes("text-lg font-bold")
                in_nama = ui.input(
                    "Nama", value=model.pengurus_inti().get(jabatan, "")
                ).classes("w-full")
                if model.terkunci(jabatan):
                    in_nama.disable()
                    ui.label(
                        "Jabatan ini dikunci oleh build aplikasi (identitas.py)."
                    ).classes("text-xs text-amber-600")

                def simpan():
                    model.simpan_pengurus(jabatan, (in_nama.value or "").strip())
                    d.close()
                    muat_inti()

                with ui.row():
                    ui.button("Simpan", icon="save", on_click=simpan)
                    ui.button("Batal", icon="close", on_click=d.close).props("outline")
            d.open()

        # ------------------------------------------------------ seksi-seksi
        with ui.row().classes("w-full items-center justify-between mt-6"):
            ui.label("SEKSI-SEKSI").classes("text-base font-bold text-slate-700")
            ui.button("Tambah Seksi", icon="add", on_click=lambda: dialog_seksi()).props(
                "outline dense"
            )

        kotak_seksi = ui.row().classes("w-full gap-4 flex-wrap")

        def muat_seksi():
            kotak_seksi.clear()
            daftar = model.daftar_seksi()
            with kotak_seksi:
                if not daftar:
                    ui.label("Belum ada seksi — klik “Tambah Seksi”.").classes(
                        "text-sm text-slate-400"
                    )
                for s in daftar:
                    with ui.card().classes("flex-1 min-w-64 p-4 border-l-4 border-teal-500"):
                        with ui.row().classes("w-full items-center justify-between"):
                            ui.label(s["nama_seksi"]).classes("font-bold text-slate-700")
                            with ui.row().classes("gap-1"):
                                ui.button(
                                    icon="edit",
                                    on_click=lambda x=s: dialog_seksi(x),
                                ).props("flat dense round size=sm")
                                ui.button(
                                    icon="delete",
                                    on_click=lambda x=s: hapus_seksi(x),
                                ).props("flat dense round size=sm color=negative")
                        ui.label(f"Ketua seksi: {s['ketua_seksi'] or '-'}").classes(
                            "text-sm text-slate-500"
                        )

        def dialog_seksi(s=None):
            judul = "Edit Seksi" if s else "Tambah Seksi"
            with ui.dialog() as d, ui.card().classes("w-96"):
                ui.label(judul).classes("text-lg font-bold")
                in_nama = ui.input(
                    "Nama seksi", value=(s["nama_seksi"] if s else "")
                ).classes("w-full")
                in_ketua = ui.input(
                    "Ketua seksi", value=(s["ketua_seksi"] if s else "")
                ).classes("w-full")

                def simpan():
                    nama = (in_nama.value or "").strip()
                    if not nama:
                        in_nama.props("color=negative")
                        return
                    ketua = (in_ketua.value or "").strip()
                    if s:
                        model.ubah_seksi(s["id"], nama, ketua)
                    else:
                        model.tambah_seksi(nama, ketua)
                    d.close()
                    muat_seksi()

                with ui.row():
                    ui.button("Simpan", icon="save", on_click=simpan)
                    ui.button("Batal", icon="close", on_click=d.close).props("outline")
            d.open()

        def hapus_seksi(s):
            with ui.dialog() as d, ui.card().classes("w-96"):
                ui.label(f"Hapus seksi “{s['nama_seksi']}”?").classes("text-base")
                with ui.row():
                    ui.button(
                        "Hapus",
                        icon="delete",
                        on_click=lambda: (model.hapus_seksi(s["id"]), d.close(), muat_seksi()),
                    ).props("color=negative")
                    ui.button("Batal", on_click=d.close).props("outline")
            d.open()

        muat_inti()
        muat_seksi()
