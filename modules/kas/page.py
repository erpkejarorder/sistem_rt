"""Halaman antarmuka modul Kas & Keuangan RT."""

import time
from datetime import date, datetime
from urllib.parse import quote

from nicegui import ui

from core.layout import frame_aplikasi
from modules.kas import model
from modules.kas.service import (
    cetak_laporan_kas,
    export_kas_ke_excel,
    format_rupiah,
    label_periode,
)
from modules.pengaturan.model import ambil_profil

MENU_INFO = {
    "label": "Kas & Keuangan",
    "icon": "payments",
    "route": "/kas",
    "order": 3,
}


@ui.page("/kas")
def halaman_kas():
    bulan_ini = date.today().strftime("%Y-%m")
    state = {"bulan": bulan_ini, "jenis": "Semua", "cari": ""}

    with frame_aplikasi("Kas & Keuangan RT"):
        # Ringkasan saldo
        with ui.row().classes("w-full gap-4 flex-wrap"):
            with ui.card().classes("flex-1 min-w-52 p-4 bg-primary text-white"):
                ui.label("SALDO KAS RT").classes("text-xs font-bold opacity-80")
                lbl_saldo = ui.label("-").classes("text-2xl font-bold")
            with ui.card().classes("flex-1 min-w-52 p-4 border-l-4 border-green-500"):
                ui.label("PEMASUKAN BULAN INI").classes("text-xs font-bold text-slate-500")
                lbl_masuk = ui.label("-").classes("text-xl font-bold text-green-700")
            with ui.card().classes("flex-1 min-w-52 p-4 border-l-4 border-red-500"):
                ui.label("PENGELUARAN BULAN INI").classes("text-xs font-bold text-slate-500")
                lbl_keluar = ui.label("-").classes("text-xl font-bold text-red-700")
            with ui.card().classes("flex-1 min-w-40 p-4 border-l-4 border-slate-400"):
                ui.label("TOTAL TRANSAKSI").classes("text-xs font-bold text-slate-500")
                lbl_jumlah = ui.label("-").classes("text-xl font-bold text-slate-700")

        # Dialog form transaksi
        dialog_form = ui.dialog()
        with dialog_form, ui.card().classes("w-full max-w-xl p-6"):
            judul_dialog = ui.label("Tambah Transaksi Kas").classes("text-lg font-bold mb-3")
            edit_id = {"value": None}

            in_tanggal = ui.input("Tanggal (YYYY-MM-DD)", value=date.today().isoformat())
            in_jenis = ui.select(
                list(model.JENIS_TRANSAKSI),
                label="Jenis Transaksi",
                value="Masuk",
            )
            in_kategori = ui.select(
                list(model.KATEGORI_MASUK),
                label="Kategori",
                value=model.KATEGORI_MASUK[0],
            )
            in_uraian = ui.input("Uraian Transaksi", placeholder="Contoh: Iuran warga Blok A")
            in_nominal = ui.number("Nominal (Rp)", value=0, min=0, precision=0)
            in_pihak = ui.input("Penyetor / Penerima", placeholder="Nama warga atau pihak")
            in_petugas = ui.input("Petugas Pencatat")

            def ganti_jenis(e):
                daftar = (
                    model.KATEGORI_MASUK if e.value == "Masuk" else model.KATEGORI_KELUAR
                )
                in_kategori.options = list(daftar)
                in_kategori.value = daftar[0]
                in_kategori.update()

            in_jenis.on_value_change(ganti_jenis)

            def simpan_form():
                if not in_tanggal.value or not in_uraian.value:
                    ui.notify("Tanggal dan uraian wajib diisi!", type="warning")
                    return
                try:
                    datetime.strptime(in_tanggal.value.strip(), "%Y-%m-%d")
                except ValueError:
                    ui.notify("Format tanggal harus YYYY-MM-DD", type="warning")
                    return
                if not in_nominal.value or in_nominal.value <= 0:
                    ui.notify("Nominal harus lebih dari 0.", type="warning")
                    return

                payload = {
                    "tanggal": in_tanggal.value.strip(),
                    "jenis": in_jenis.value,
                    "kategori": in_kategori.value,
                    "uraian": in_uraian.value,
                    "nominal": int(in_nominal.value),
                    "pihak": in_pihak.value or "",
                    "petugas": in_petugas.value or "",
                }
                try:
                    if edit_id["value"] is None:
                        model.tambah_transaksi(payload)
                        ui.notify("Transaksi kas berhasil dicatat.", type="positive")
                    else:
                        model.ubah_transaksi(edit_id["value"], payload)
                        ui.notify("Transaksi kas berhasil diperbarui.", type="positive")
                    dialog_form.close()
                    muat_ulang()
                except Exception as err:
                    ui.notify(f"Gagal menyimpan transaksi: {err}", type="negative")

            with ui.row().classes("w-full justify-end gap-2 mt-4"):
                ui.button("Batal", on_click=dialog_form.close).props("flat")
                ui.button("Simpan", icon="save", on_click=simpan_form).classes("bg-primary text-white")

        def buka_tambah():
            edit_id["value"] = None
            judul_dialog.text = "Tambah Transaksi Kas"
            in_tanggal.value = date.today().isoformat()
            in_jenis.value = "Masuk"
            in_kategori.options = list(model.KATEGORI_MASUK)
            in_kategori.value = model.KATEGORI_MASUK[0]
            in_uraian.value = ""
            in_nominal.value = 0
            in_pihak.value = ""
            in_petugas.value = ambil_profil().get("nama_ketua_rt", "")
            in_kategori.update()
            dialog_form.open()

        def buka_edit(transaksi_id: int):
            trx = model.ambil_transaksi_by_id(transaksi_id)
            if not trx:
                return
            edit_id["value"] = transaksi_id
            judul_dialog.text = "Edit Transaksi Kas"
            in_tanggal.value = trx["tanggal"]
            in_jenis.value = trx["jenis"]
            in_kategori.options = list(
                model.KATEGORI_MASUK if trx["jenis"] == "Masuk" else model.KATEGORI_KELUAR
            )
            in_kategori.value = trx["kategori"]
            in_uraian.value = trx["uraian"]
            in_nominal.value = trx["nominal"]
            in_pihak.value = trx["pihak"]
            in_petugas.value = trx["petugas"]
            in_kategori.update()
            dialog_form.open()

        # Dialog preview PDF laporan
        pdf_terakhir = {"path": None}
        dialog_preview = ui.dialog()
        with dialog_preview, ui.card().classes("w-full max-w-5xl p-4"):
            ui.label("Pratinjau Laporan Kas").classes("text-lg font-bold mb-2")
            ui.label(
                "Periksa dulu isinya, lalu cetak atau unduh."
            ).classes("text-xs text-slate-500 mb-1")
            lbl_file_pdf = ui.label("").classes("text-xs text-slate-500 mb-2")
            preview_pdf = ui.html("").classes("w-full")

            def unduh_pdf():
                if pdf_terakhir["path"]:
                    ui.download(str(pdf_terakhir["path"]))
                else:
                    ui.notify("Belum ada laporan PDF yang dibuat.", type="warning")

            def cetak_pdf():
                if pdf_terakhir["path"]:
                    ui.navigate.to(
                        f"/preview_pdf/{quote(pdf_terakhir['path'].name)}"
                        f"?t={int(time.time() * 1000)}",
                        new_tab=True,
                    )
                else:
                    ui.notify("Belum ada laporan PDF yang dibuat.", type="warning")

            with ui.row().classes("w-full justify-end gap-2 mt-2"):
                ui.button("Tutup", on_click=dialog_preview.close).props("flat")
                ui.button("Cetak", icon="print", on_click=cetak_pdf).props("outline")
                ui.button("Unduh PDF", icon="download", on_click=unduh_pdf).classes("bg-secondary text-white")

        def data_terfilter() -> list[dict]:
            return model.ambil_daftar_transaksi(state["bulan"], state["jenis"], state["cari"])

        def proses_export():
            ringkasan = model.hitung_ringkasan(state["bulan"])
            file_xlsx = export_kas_ke_excel(data_terfilter(), ringkasan, state["bulan"])
            ui.download(str(file_xlsx))
            ui.notify("Laporan Excel berhasil dibuat.", type="positive")

        def proses_cetak():
            ringkasan = model.hitung_ringkasan(state["bulan"])
            file_pdf = cetak_laporan_kas(
                data_terfilter(), ringkasan, state["bulan"], ambil_profil()
            )
            pdf_terakhir["path"] = file_pdf
            preview_pdf.content = (
                f'<iframe src="/preview_pdf/{quote(file_pdf.name)}" '
                'style="width:100%;height:65vh;border:1px solid #e2e8f0;border-radius:8px"></iframe>'
            )
            lbl_file_pdf.text = f"File: {file_pdf.name}"
            dialog_preview.open()

        # Kontrol filter
        daftar_bulan = ["Semua", bulan_ini]
        for bulan in model.daftar_bulan_tersedia():
            if bulan not in daftar_bulan:
                daftar_bulan.append(bulan)

        with ui.card().classes("w-full p-4"):
            with ui.row().classes("w-full items-center justify-between gap-3 flex-wrap"):
                with ui.row().classes("items-center gap-3 flex-wrap"):
                    ui.select(
                        daftar_bulan,
                        label="Periode",
                        value=bulan_ini,
                        on_change=lambda e: (state.update({"bulan": e.value}), muat_ulang()),
                    ).props("outlined dense").classes("w-44")
                    ui.select(
                        ["Semua", "Masuk", "Keluar"],
                        label="Jenis",
                        value="Semua",
                        on_change=lambda e: (state.update({"jenis": e.value}), muat_ulang()),
                    ).props("outlined dense").classes("w-36")
                    ui.input(
                        placeholder="Cari uraian / kategori / pihak...",
                        on_change=lambda e: (state.update({"cari": e.value or ""}), muat_ulang()),
                    ).props("outlined dense clearable").classes("w-72")

                with ui.row().classes("items-center gap-2"):
                    ui.button("Tambah Transaksi", icon="add", on_click=buka_tambah).classes("bg-primary text-white")
                    ui.button("Export Excel", icon="table_view", on_click=proses_export).props("outline")
                    ui.button("Cetak Laporan", icon="picture_as_pdf", on_click=proses_cetak).props("outline")

        tabel = ui.table(
            columns=[
                {"name": "tanggal", "label": "Tanggal", "field": "tanggal", "sortable": True, "align": "left"},
                {"name": "jenis", "label": "Jenis", "field": "jenis", "align": "center"},
                {"name": "kategori", "label": "Kategori", "field": "kategori", "align": "left"},
                {"name": "uraian", "label": "Uraian", "field": "uraian", "align": "left"},
                {"name": "pihak", "label": "Pihak", "field": "pihak", "align": "left"},
                {"name": "nominal", "label": "Nominal", "field": "nominal", "align": "right"},
                {"name": "aksi", "label": "Aksi", "field": "aksi", "align": "center"},
            ],
            rows=[],
            row_key="id",
            pagination=15,
        ).classes("w-full shadow-sm")

        tabel.add_slot(
            "body-cell-jenis",
            """
            <q-td :props="props">
                <q-badge :color="props.row.jenis === 'Masuk' ? 'green' : 'red'" outline>
                    {{ props.row.jenis }}
                </q-badge>
            </q-td>
            """,
        )
        tabel.add_slot(
            "body-cell-nominal",
            """
            <q-td :props="props" class="text-right font-mono">
                <span :class="props.row.jenis === 'Masuk' ? 'text-green-700' : 'text-red-700'">
                    {{ props.value }}
                </span>
            </q-td>
            """,
        )
        tabel.add_slot(
            "body-cell-aksi",
            """
            <q-td :props="props">
                <q-btn flat dense round icon="edit" color="primary" @click="$parent.$emit('edit_row', props.row.id)" />
                <q-btn flat dense round icon="delete" color="negative" @click="$parent.$emit('hapus_row', props.row)" />
            </q-td>
            """,
        )
        tabel.on("edit_row", lambda e: buka_edit(e.args))

        def konfirmasi_hapus(row: dict):
            with ui.dialog() as dlg, ui.card().classes("p-5"):
                ui.label(f"Hapus transaksi '{row['uraian']}'?").classes("font-bold")
                ui.label("Saldo kas akan dihitung ulang otomatis.").classes("text-xs text-slate-500 mt-1")

                def jalankan():
                    model.hapus_transaksi(row["id"])
                    dlg.close()
                    muat_ulang()
                    ui.notify("Transaksi berhasil dihapus.", type="positive")

                with ui.row().classes("justify-end w-full gap-2 mt-4"):
                    ui.button("Batal", on_click=dlg.close).props("flat")
                    ui.button("Hapus", icon="delete", color="negative", on_click=jalankan)
            dlg.open()

        tabel.on("hapus_row", lambda e: konfirmasi_hapus(e.args))
        lbl_ringkasan = ui.label("").classes("text-xs text-slate-500")

        def muat_ulang():
            rows = data_terfilter()
            for row in rows:
                tanda = "+" if row["jenis"] == "Masuk" else "-"
                row["nominal"] = f"{tanda} {format_rupiah(row['nominal'])}"
            tabel.rows = rows
            ringkasan = model.hitung_ringkasan(state["bulan"])
            lbl_saldo.text = format_rupiah(ringkasan["saldo"])
            lbl_masuk.text = format_rupiah(ringkasan["bulan_masuk"])
            lbl_keluar.text = format_rupiah(ringkasan["bulan_keluar"])
            lbl_jumlah.text = str(ringkasan["jumlah_transaksi"])
            lbl_ringkasan.text = (
                f"Menampilkan {len(rows)} transaksi • Periode: {label_periode(state['bulan'])}"
            )

        muat_ulang()
