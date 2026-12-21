"""Ringkasan kondisi RT saat ini."""

from datetime import date

from nicegui import ui

from core.layout import frame_aplikasi
from modules.kas import model as kas_model
from modules.kas.service import format_rupiah
from modules.pengaturan.model import ambil_profil
from modules.surat import service as surat_service
from modules.warga import model as warga_model

MENU_INFO = {
    "label": "Dashboard",
    "icon": "dashboard",
    "route": "/dashboard",
    "order": 0,
}


@ui.page("/dashboard")
def halaman_dashboard():
    profil = ambil_profil()
    warga = warga_model.ambil_daftar_warga()
    aktif = [w for w in warga if w["status_warga"] == "Aktif"]
    kk = len({w["nomor_kk"] for w in aktif if w["nomor_kk"]})
    ringkasan = kas_model.hitung_ringkasan(date.today().strftime("%Y-%m"))
    surat = surat_service.ambil_arsip()
    surat_bulan_ini = [
        s for s in surat if s["tanggal_surat"].startswith(date.today().strftime("%Y-%m"))
    ]

    with frame_aplikasi("Dashboard RT"):
        ui.label(
            f"RT {profil.get('nomor_rt', '001')} / RW {profil.get('nomor_rw', '001')} - "
            f"Kelurahan {profil.get('kelurahan', '-')}"
        ).classes("text-sm text-slate-500")

        with ui.row().classes("w-full gap-4 flex-wrap"):
            for label, nilai, warna in (
                ("Warga Aktif", str(len(aktif)), "bg-primary"),
                ("Kartu Keluarga", str(kk), "bg-secondary"),
                ("Saldo Kas", format_rupiah(ringkasan["saldo"]), "bg-green-700"),
                ("Surat Bulan Ini", str(len(surat_bulan_ini)), "bg-amber-600"),
            ):
                with ui.card().classes(f"flex-1 min-w-44 p-4 text-white {warna}"):
                    ui.label(label).classes("text-xs font-bold opacity-80")
                    ui.label(nilai).classes("text-xl font-bold")

        ui.label("Akses Cepat").classes("text-base font-bold text-slate-700 mt-2")
        with ui.row().classes("w-full gap-3 flex-wrap"):
            for label, ikon, rute in (
                ("Data Warga", "groups", "/warga"),
                ("Kas & Keuangan", "payments", "/kas"),
                ("Cetak Surat", "description", "/surat"),
                ("Pengaturan", "settings", "/pengaturan"),
            ):
                ui.button(label, icon=ikon, on_click=lambda r=rute: ui.navigate.to(r)).props("outline")

        with ui.row().classes("w-full gap-4 flex-wrap items-start mt-2"):
            with ui.column().classes("flex-1 min-w-80 gap-2"):
                ui.label("Transaksi Kas Terakhir").classes("text-base font-bold text-slate-700")
                ui.table(
                    columns=[
                        {"name": "tanggal", "label": "Tanggal", "field": "tanggal"},
                        {"name": "uraian", "label": "Uraian", "field": "uraian"},
                        {"name": "jenis", "label": "Jenis", "field": "jenis"},
                        {"name": "nominal", "label": "Nominal", "field": "nominal"},
                    ],
                    rows=[
                        {
                            **trx,
                            "nominal": f"{'+' if trx['jenis'] == 'Masuk' else '-'} "
                            f"{format_rupiah(trx['nominal'])}",
                        }
                        for trx in kas_model.ambil_daftar_transaksi()[:5]
                    ],
                    row_key="id",
                ).classes("w-full")

            with ui.column().classes("flex-1 min-w-80 gap-2"):
                ui.label("Arsip Surat Terakhir").classes("text-base font-bold text-slate-700")
                ui.table(
                    columns=[
                        {"name": "nomor_surat", "label": "Nomor", "field": "nomor_surat"},
                        {"name": "tanggal_surat", "label": "Tanggal", "field": "tanggal_surat"},
                        {"name": "nama_warga", "label": "Nama", "field": "nama_warga"},
                    ],
                    rows=surat[:5],
                    row_key="id",
                ).classes("w-full")
