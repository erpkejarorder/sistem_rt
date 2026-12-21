from nicegui import events, ui
from core.layout import frame_aplikasi
from modules.warga.model import (
    ambil_daftar_warga,
    ambil_warga_by_id,
    hapus_warga,
    tambah_warga,
    ubah_warga,
)
from modules.warga.service import (
    buat_template_import_excel,
    export_warga_ke_excel,
    import_warga_dari_excel,
)

MENU_INFO = {
    "label": "Data Warga & KK",
    "icon": "groups",
    "route": "/warga",
    "order": 1,
}


@ui.page("/warga")
def halaman_warga():
    state = {"kata_kunci": "", "filter": "Semua"}

    with frame_aplikasi("Database Warga & Kartu Keluarga"):
        # Dialog Form Tambah / Edit Warga
        dialog_form = ui.dialog()
        with dialog_form, ui.card().classes("w-full max-w-2xl p-6"):
            judul_dialog = ui.label("Tambah Data Warga").classes("text-lg font-bold text-slate-800 mb-2")
            edit_id = {"value": None}

            with ui.grid(columns=2).classes("w-full gap-3"):
                in_kk = ui.input("Nomor KK *")
                in_nik = ui.input("NIK (16 Digit) *")
                in_nama = ui.input("Nama Lengkap *")
                in_jk = ui.select(["Laki-laki", "Perempuan"], label="Jenis Kelamin", value="Laki-laki")
                in_tmp_lahir = ui.input("Tempat Lahir")
                in_tgl_lahir = ui.input("Tanggal Lahir (YYYY-MM-DD)", placeholder="1990-08-17")
                in_agama = ui.select(
                    ["Islam", "Kristen", "Katolik", "Hindu", "Buddha", "Konghucu"],
                    label="Agama",
                    value="Islam",
                )
                in_pekerjaan = ui.input("Pekerjaan")
                in_kawin = ui.select(
                    ["Belum Kawin", "Kawin", "Cerai Hidup", "Cerai Mati"],
                    label="Status Perkawinan",
                    value="Kawin",
                )
                in_keluarga = ui.select(
                    ["Kepala Keluarga", "Istri", "Anak", "Famili Lain"],
                    label="Status dalam Keluarga",
                    value="Kepala Keluarga",
                )
                in_alamat = ui.input("Alamat / Blok Rumah")
                in_hp = ui.input("Nomor HP / WhatsApp")
                in_status = ui.select(
                    ["Aktif", "Pindah", "Meninggal"],
                    label="Status Warga",
                    value="Aktif",
                )
                in_ket = ui.input("Keterangan Khusus (misal: Penerima Bansos)")

            def simpan_form():
                if not in_kk.value or not in_nik.value or not in_nama.value:
                    ui.notify("Nomor KK, NIK, dan Nama Lengkap wajib diisi!", type="negative")
                    return

                payload = {
                    "nomor_kk": in_kk.value,
                    "nik": in_nik.value,
                    "nama_lengkap": in_nama.value,
                    "jenis_kelamin": in_jk.value,
                    "tempat_lahir": in_tmp_lahir.value,
                    "tanggal_lahir": in_tgl_lahir.value,
                    "agama": in_agama.value,
                    "pekerjaan": in_pekerjaan.value,
                    "status_perkawinan": in_kawin.value,
                    "status_dalam_keluarga": in_keluarga.value,
                    "alamat_blok": in_alamat.value,
                    "nomor_hp": in_hp.value,
                    "status_warga": in_status.value,
                    "keterangan_khusus": in_ket.value,
                }
                try:
                    if edit_id["value"] is None:
                        tambah_warga(payload)
                        ui.notify("Data warga berhasil ditambahkan!", type="positive")
                    else:
                        ubah_warga(edit_id["value"], payload)
                        ui.notify("Data warga berhasil diperbarui!", type="positive")
                    dialog_form.close()
                    muat_ulang_tabel()
                except Exception as err:
                    ui.notify(f"Gagal menyimpan (cek duplikasi NIK): {err}", type="negative")

            with ui.row().classes("w-full justify-end gap-2 mt-4"):
                ui.button("Batal", on_click=dialog_form.close).props("flat")
                ui.button("Simpan Data", icon="save", on_click=simpan_form).classes("bg-primary text-white")

        def buka_form_tambah():
            edit_id["value"] = None
            judul_dialog.text = "Tambah Data Warga Baru"
            for field in [in_kk, in_nik, in_nama, in_tmp_lahir, in_tgl_lahir, in_pekerjaan, in_alamat, in_hp, in_ket]:
                field.value = ""
            in_jk.value = "Laki-laki"
            in_agama.value = "Islam"
            in_kawin.value = "Kawin"
            in_keluarga.value = "Kepala Keluarga"
            in_status.value = "Aktif"
            dialog_form.open()

        def buka_form_edit(warga_id: int):
            w = ambil_warga_by_id(warga_id)
            if not w:
                return
            edit_id["value"] = warga_id
            judul_dialog.text = f"Edit Data: {w['nama_lengkap']}"
            in_kk.value = w["nomor_kk"]
            in_nik.value = w["nik"]
            in_nama.value = w["nama_lengkap"]
            in_jk.value = w["jenis_kelamin"]
            in_tmp_lahir.value = w["tempat_lahir"]
            in_tgl_lahir.value = w["tanggal_lahir"]
            in_agama.value = w["agama"]
            in_pekerjaan.value = w["pekerjaan"]
            in_kawin.value = w["status_perkawinan"]
            in_keluarga.value = w["status_dalam_keluarga"]
            in_alamat.value = w["alamat_blok"]
            in_hp.value = w["nomor_hp"]
            in_status.value = w["status_warga"]
            in_ket.value = w["keterangan_khusus"]
            dialog_form.open()

        # Dialog Import Excel
        dialog_import = ui.dialog()
        with dialog_import, ui.card().classes("w-full max-w-md p-6"):
            ui.label("Import Data Warga dari Excel (.xlsx)").classes("text-lg font-bold mb-1")
            ui.label("Gunakan format kolom sesuai template agar data masuk otomatis.").classes("text-xs text-slate-500 mb-3")

            def unduh_template():
                path = buat_template_import_excel()
                ui.download(str(path))

            ui.button("Unduh Template Excel", icon="download", on_click=unduh_template).props("outline").classes("mb-3 w-full")

            async def proses_upload(e: events.UploadEventArguments):
                if not e.file.name.lower().endswith(".xlsx"):
                    ui.notify("Format file harus .xlsx", type="warning")
                    return
                try:
                    berhasil, dilewati = import_warga_dari_excel(await e.file.read())
                except Exception as err:
                    ui.notify(f"Gagal membaca file Excel: {err}", type="negative")
                    return
                ui.notify(f"Import selesai: {berhasil} masuk, {dilewati} dilewati (NIK sudah ada).", type="positive")
                dialog_import.close()
                muat_ulang_tabel()

            ui.upload(label="Pilih File .xlsx", auto_upload=True, on_upload=proses_upload).props("accept=.xlsx").classes("w-full")

        # Baris Kontrol Atas: Pencarian, Filter Demografi, & Tombol Aksi
        with ui.card().classes("w-full p-4 shadow-sm"):
            with ui.row().classes("w-full items-center justify-between gap-4 flex-wrap"):
                with ui.row().classes("items-center gap-3 flex-wrap"):
                    ui.input(
                        placeholder="Cari Nama / NIK / No. KK / Blok...",
                        on_change=lambda e: (state.update({"kata_kunci": e.value}), muat_ulang_tabel()),
                    ).props("outlined dense clearable").classes("w-72")

                    ui.select(
                        ["Semua", "Warga Aktif", "Kepala Keluarga", "Balita (< 5 Th)", "Lansia (>= 60 Th)", "Pindah / Meninggal"],
                        value="Semua",
                        label="Filter Demografi",
                        on_change=lambda e: (state.update({"filter": e.value}), muat_ulang_tabel()),
                    ).props("outlined dense").classes("w-52")

                with ui.row().classes("items-center gap-2"):
                    ui.button("Tambah Warga", icon="person_add", on_click=buka_form_tambah).classes("bg-primary text-white")
                    ui.button("Import Excel", icon="upload_file", on_click=dialog_import.open).props("outline")

                    def proses_export():
                        data_saat_ini = ambil_daftar_warga(state["kata_kunci"], state["filter"])
                        file_xlsx = export_warga_ke_excel(data_saat_ini)
                        ui.download(str(file_xlsx))
                        ui.notify(f"Berhasil mengekspor {len(data_saat_ini)} data warga.", type="positive")

                    ui.button("Export Excel", icon="table_view", on_click=proses_export).classes("bg-secondary text-white")

        # Tabel Data Warga
        kolom_tabel = [
            {"name": "nomor_kk", "label": "No. KK", "field": "nomor_kk", "sortable": True, "align": "left"},
            {"name": "nik", "label": "NIK", "field": "nik", "sortable": True, "align": "left"},
            {"name": "nama_lengkap", "label": "Nama Lengkap", "field": "nama_lengkap", "sortable": True, "align": "left"},
            {"name": "status_dalam_keluarga", "label": "Status KK", "field": "status_dalam_keluarga", "align": "left"},
            {"name": "umur", "label": "Umur", "field": "umur", "align": "center"},
            {"name": "alamat_blok", "label": "Alamat / Blok", "field": "alamat_blok", "sortable": True, "align": "left"},
            {"name": "status_warga", "label": "Status", "field": "status_warga", "align": "center"},
            {"name": "aksi", "label": "Aksi", "field": "aksi", "align": "center"},
        ]

        tabel = ui.table(columns=kolom_tabel, rows=[], row_key="id", pagination=15).classes("w-full shadow-sm")

        # Slot tombol Edit & Hapus di kolom Aksi
        tabel.add_slot(
            "body-cell-aksi",
            """
            <q-td :props="props">
                <q-btn flat dense round icon="edit" color="primary" @click="$parent.$emit('edit_row', props.row.id)" />
                <q-btn flat dense round icon="delete" color="negative" @click="$parent.$emit('delete_row', props.row)" />
            </q-td>
            """,
        )
        tabel.on("edit_row", lambda e: buka_form_edit(e.args))

        def konfirmasi_hapus(row: dict):
            with ui.dialog() as dlg, ui.card().classes("p-5"):
                ui.label(f"Hapus data warga '{row['nama_lengkap']}'?").classes("font-bold")
                ui.label("Tindakan ini tidak dapat dibatalkan.").classes("text-xs text-slate-500 mt-1")

                def jalankan_hapus():
                    hapus_warga(row["id"])
                    dlg.close()
                    muat_ulang_tabel()
                    ui.notify("Data warga berhasil dihapus.", type="positive")

                with ui.row().classes("justify-end w-full gap-2 mt-4"):
                    ui.button("Batal", on_click=dlg.close).props("flat")
                    ui.button("Hapus", icon="delete", color="negative", on_click=jalankan_hapus)
            dlg.open()

        tabel.on("delete_row", lambda e: konfirmasi_hapus(e.args))

        label_ringkasan = ui.label("").classes("text-xs text-slate-500")

        def muat_ulang_tabel():
            rows = ambil_daftar_warga(state["kata_kunci"], state["filter"])
            tabel.rows = rows
            label_ringkasan.text = f"Menampilkan {len(rows)} data warga (Filter: {state['filter']})"

        muat_ulang_tabel()
