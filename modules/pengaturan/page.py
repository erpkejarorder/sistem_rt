from nicegui import events, ui

import identitas
from core.layout import frame_aplikasi
from modules.pengaturan.model import ambil_profil, simpan_profil
from modules.pengaturan.service import (
    buat_backup,
    cari_aset,
    hapus_gambar_aset,
    pulihkan_backup,
    simpan_gambar_aset,
    url_aset,
)

MENU_INFO = {
    "label": "Pengaturan & Backup",
    "icon": "settings",
    "route": "/pengaturan",
    "order": 99,
}


@ui.page("/pengaturan")
def halaman_pengaturan():
    profil = ambil_profil()

    with frame_aplikasi("Pengaturan Profil RT & Backup"):
        with ui.row().classes("w-full gap-6 items-start"):
            # Kartu Kiri: Form Profil RT untuk Kop & TTD Surat
            with ui.card().classes("flex-1 p-6 shadow-sm"):
                ui.label("Identitas Wilayah & Pengurus RT").classes("text-lg font-bold text-slate-800 mb-2")
                ui.label("Data ini otomatis dicetak pada Kop Surat dan Tanda Tangan PDF.").classes("text-xs text-slate-500 mb-4")

                if identitas.PROFIL_KUNCI:
                    ui.label(
                        "Sebagian data dikunci oleh build aplikasi (file identitas.py) "
                        "dan tidak bisa diubah di sini."
                    ).classes("text-xs text-amber-600 mb-3")

                def input_profil(label: str, key: str):
                    komponen = ui.input(label, value=profil.get(key, ""))
                    if key in identitas.PROFIL_KUNCI:
                        komponen.disable()
                    return komponen

                with ui.grid(columns=2).classes("w-full gap-4"):
                    in_rt = input_profil("Nomor RT", "nomor_rt")
                    in_rw = input_profil("Nomor RW", "nomor_rw")
                    in_kel = input_profil("Kelurahan / Desa", "kelurahan")
                    in_kec = input_profil("Kecamatan", "kecamatan")
                    in_kota = input_profil("Kota / Kabupaten", "kota_kabupaten")
                    in_hp = input_profil("No. HP Sekretariat", "nomor_hp_rt")

                in_alamat = input_profil("Alamat Sekretariat RT", "alamat_sekretariat").classes("w-full mt-2")

                with ui.grid(columns=2).classes("w-full gap-4 mt-2"):
                    in_ketua = input_profil("Nama Ketua RT", "nama_ketua_rt")
                    in_sekre = input_profil("Nama Sekretaris RT", "nama_sekretaris")

                def proses_simpan():
                    simpan_profil({
                        "nomor_rt": in_rt.value,
                        "nomor_rw": in_rw.value,
                        "kelurahan": in_kel.value,
                        "kecamatan": in_kec.value,
                        "kota_kabupaten": in_kota.value,
                        "alamat_sekretariat": in_alamat.value,
                        "nama_ketua_rt": in_ketua.value,
                        "nama_sekretaris": in_sekre.value,
                        "nomor_hp_rt": in_hp.value,
                    })
                    ui.notify("Profil RT berhasil disimpan!", type="positive")

                ui.button("Simpan Pengaturan", icon="save", on_click=proses_simpan).classes("mt-4 bg-primary text-white")

            # Kartu Kanan: Backup Database SQLite
            with ui.card().classes("w-80 p-6 shadow-sm"):
                ui.label("Keamanan Data").classes("text-lg font-bold text-slate-800 mb-2")
                ui.label("Unduh salinan database secara berkala agar data warga dan arsip surat aman.").classes("text-xs text-slate-500 mb-4")

                def proses_backup():
                    try:
                        tujuan = buat_backup()
                    except Exception as err:
                        ui.notify(f"Gagal membuat backup: {err}", type="negative")
                        return
                    ui.download(str(tujuan))
                    ui.notify(f"Backup berhasil dibuat: {tujuan.name}", type="positive")

                ui.button(
                    "Backup & Unduh Database",
                    icon="cloud_download",
                    on_click=proses_backup,
                ).classes("w-full bg-secondary text-white")

                ui.separator().classes("my-4")
                ui.label("Pulihkan Database").classes("text-sm font-bold text-slate-700")

                async def proses_pulihkan(e: events.UploadEventArguments):
                    if not e.file.name.lower().endswith(".db"):
                        ui.notify("File harus berformat .db", type="warning")
                        return
                    try:
                        info = pulihkan_backup(await e.file.read())
                    except Exception as err:
                        ui.notify(f"Gagal memulihkan database: {err}", type="negative")
                        return
                    pesan = "Database berhasil dipulihkan. Silakan muat ulang halaman."
                    if info["backup_lama"]:
                        pesan += f" Database sebelumnya tersimpan di {info['backup_lama'].name}."
                    ui.notify(pesan, type="positive")

                ui.upload(
                    label="Pilih File Backup (.db)",
                    auto_upload=True,
                    on_upload=proses_pulihkan,
                ).props("accept=.db").classes("w-full")

        # Kartu bawah: Ganti Logo & Tanda Tangan (disimpan di folder assets/)
        with ui.card().classes("w-full p-6 shadow-sm"):
            ui.label("Logo & Tanda Tangan PDF").classes("text-lg font-bold text-slate-800 mb-2")
            ui.label(
                "Gambar disimpan di folder assets/ dan otomatis dipakai pada kop surat "
                "& blok tanda tangan semua PDF (surat, laporan kas)."
            ).classes("text-xs text-slate-500 mb-4")

            with ui.row().classes("w-full gap-8 items-start"):

                def buat_blok_aset(jenis: str, judul: str, hint: str):
                    ui.label(judul).classes("font-semibold text-slate-700")
                    img = ui.image("").classes("w-64 h-32 object-contain border rounded bg-slate-50")
                    lbl_kosong = ui.label(hint).classes("text-xs text-slate-500")

                    def segarkan():
                        ada = cari_aset(jenis) is not None
                        img.set_visibility(ada)
                        lbl_kosong.set_visibility(not ada)
                        if ada:
                            img.set_source(url_aset(jenis))

                    async def unggah(e: events.UploadEventArguments):
                        try:
                            simpan_gambar_aset(jenis, e.file.name, await e.file.read())
                        except Exception as err:
                            ui.notify(f"Gagal menyimpan gambar: {err}", type="negative")
                            return
                        segarkan()
                        ui.notify(f"{judul} berhasil diperbarui.", type="positive")

                    ui.upload(
                        label=f"Ganti {judul} (PNG/JPG)",
                        auto_upload=True,
                        on_upload=unggah,
                    ).props("accept=.png,.jpg,.jpeg").classes("w-full")

                    def hapus():
                        if hapus_gambar_aset(jenis):
                            segarkan()
                            ui.notify(f"{judul} dihapus.", type="positive")
                        else:
                            ui.notify(f"Belum ada {judul.lower()} untuk dihapus.", type="warning")

                    ui.button(
                        f"Hapus {judul}", icon="delete", on_click=hapus
                    ).props("outline").classes("w-full")

                    segarkan()  # tampilkan kondisi awal

                with ui.column().classes("gap-2 w-80"):
                    buat_blok_aset(
                        "logo",
                        "Logo RT",
                        "Belum ada logo. Unggah gambar PNG/JPG untuk kop surat PDF.",
                    )
                with ui.column().classes("gap-2 w-80"):
                    buat_blok_aset(
                        "ttd",
                        "Tanda Tangan / Stempel",
                        "Belum ada gambar. Unggah PNG/JPG transparan untuk blok tanda tangan.",
                    )
