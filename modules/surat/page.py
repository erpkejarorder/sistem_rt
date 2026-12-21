"""Halaman pembuatan surat, live preview PDF, dan arsip surat keluar RT."""

import time
from datetime import date
from pathlib import Path

from nicegui import ui

from core.layout import frame_aplikasi
from modules.pengaturan.model import ambil_profil
from modules.surat import service
from modules.surat.templates import ambil_template
from modules.warga.model import ambil_daftar_warga, ambil_warga_by_id

MENU_INFO = {
    "label": "Cetak Surat RT",
    "icon": "description",
    "route": "/surat",
    "order": 2,
}


@ui.page("/surat")
def halaman_surat():
    daftar_tpl = service.daftar_template()
    label_template = {item["kode"]: item["label"] for item in daftar_tpl}
    state = {
        "jenis": daftar_tpl[0]["kode"],
        "filter_jenis": "Semua",
        "cari": "",
    }
    field_inputs: dict = {}
    pdf_terakhir = {"path": None}

    with frame_aplikasi("Pembuatan & Arsip Surat RT"):
        with ui.row().classes("w-full items-start gap-4 flex-wrap"):
            # ================= KOLOM KIRI: Formulir =================
            with ui.column().classes("w-full lg:w-[520px] gap-4"):
                with ui.card().classes("w-full p-5 shadow-sm"):
                    ui.label("Formulir Pembuatan Surat").classes(
                        "text-lg font-bold text-slate-800"
                    )
                    ui.label(
                        "Pilih warga, isi detail surat, lalu cetak. "
                        "Arsip tersimpan otomatis."
                    ).classes("text-xs text-slate-500 mb-3")

                    with ui.row().classes("w-full gap-3 flex-wrap"):
                        pilih_jenis = ui.select(
                            {item["kode"]: item["label"] for item in daftar_tpl},
                            label="Jenis Surat",
                            value=state["jenis"],
                        ).classes("w-full sm:w-60")
                        in_tanggal = ui.input(
                            "Tanggal Surat (YYYY-MM-DD)",
                            value=date.today().isoformat(),
                        ).classes("w-full sm:w-48")

                    warga_options = {
                        w["id"]: f"{w['nama_lengkap']} - {w['nik']}"
                        for w in ambil_daftar_warga()
                    }
                    pilih_warga = ui.select(
                        warga_options,
                        label="Ambil Data dari Warga (opsional)",
                        with_input=True,
                        clearable=True,
                    ).classes("w-full")

                    form_container = ui.column().classes("w-full mt-3")

                    ck_massal = ui.checkbox(
                        "Cetak massal untuk semua Kepala Keluarga aktif"
                    ).classes("w-full")
                    ck_massal.set_visibility(state["jenis"] == "undangan_rapat")

                    def pilih_dari_warga(e):
                        if not e.value:
                            return
                        warga = ambil_warga_by_id(e.value)
                        if not warga:
                            return
                        pemetaan = {
                            "nama_warga": "nama_lengkap",
                            "nik_warga": "nik",
                            "alamat_warga": "alamat_blok",
                            "tempat_lahir": "tempat_lahir",
                            "tanggal_lahir": "tanggal_lahir",
                            "jenis_kelamin": "jenis_kelamin",
                            "pekerjaan": "pekerjaan",
                            "nama_pria": "nama_lengkap",
                            "nik_pria": "nik",
                        }
                        for kunci, kolom in pemetaan.items():
                            if kunci in field_inputs and warga.get(kolom):
                                field_inputs[kunci].value = warga[kolom]

                    pilih_warga.on_value_change(pilih_dari_warga)

                    def bangun_formulir(kode: str):
                        tpl = ambil_template(kode)
                        field_inputs.clear()
                        form_container.clear()
                        with form_container:
                            with ui.grid(columns=2).classes("w-full gap-3"):
                                for field in tpl.FIELDS:
                                    tipe = field.get("type", "text")
                                    nilai_awal = field.get("value", "")
                                    if tipe == "textarea":
                                        komponen = ui.textarea(
                                            field["label"], value=nilai_awal
                                        ).classes("col-span-2")
                                    elif tipe == "number":
                                        komponen = ui.number(
                                            field["label"], value=0, min=0, precision=0
                                        )
                                    elif tipe == "select":
                                        komponen = ui.select(
                                            field["options"],
                                            label=field["label"],
                                            value=nilai_awal or field["options"][0],
                                        )
                                    else:
                                        komponen = ui.input(
                                            field["label"],
                                            value=nilai_awal,
                                            placeholder="YYYY-MM-DD" if tipe == "date" else None,
                                        )
                                    field_inputs[field["key"]] = komponen

                    def ganti_jenis_surat(e):
                        state["jenis"] = e.value
                        ck_massal.set_visibility(e.value == "undangan_rapat")
                        bangun_formulir(e.value)

                    pilih_jenis.on_value_change(ganti_jenis_surat)

                    def nilai_field(key: str):
                        komponen = field_inputs.get(key)
                        if komponen is None:
                            return ""
                        nilai = komponen.value
                        if isinstance(nilai, float) and nilai.is_integer():
                            return int(nilai)
                        return nilai or ""

                    def proses_buat():
                        data = {key: nilai_field(key) for key in field_inputs}
                        data["tanggal_surat"] = in_tanggal.value or date.today().isoformat()
                        try:
                            if state["jenis"] == "undangan_rapat" and ck_massal.value:
                                hasil = service.cetak_massal_undangan(
                                    data, ambil_profil()
                                )
                                ui.notify(
                                    f"Undangan {hasil['nomor_surat']} dicetak massal "
                                    f"untuk {hasil['jumlah']} Kepala Keluarga.",
                                    type="positive",
                                )
                            else:
                                hasil = service.simpan_surat(
                                    state["jenis"], data, ambil_profil(), pilih_warga.value
                                )
                                ui.notify(
                                    f"Surat {hasil['nomor_surat']} berhasil dibuat "
                                    "dan diarsipkan.",
                                    type="positive",
                                )
                        except Exception as err:
                            ui.notify(f"Gagal membuat surat: {err}", type="negative")
                            return
                        segarkan_preview(path=hasil["file_pdf"])
                        muat_arsip()

                    with ui.row().classes("w-full justify-end gap-2 mt-4"):
                        ui.button(
                            "Kosongkan Form",
                            icon="restart_alt",
                            on_click=lambda: bangun_formulir(state["jenis"]),
                        ).props("flat")
                        ui.button(
                            "Buat & Cetak Surat",
                            icon="print",
                            on_click=proses_buat,
                        ).classes("bg-primary text-white")

                    bangun_formulir(state["jenis"])

            # ================= KOLOM KANAN: Live Preview =================
            with ui.column().classes("w-full lg:flex-1 lg:min-w-[420px] gap-4"):
                with ui.card().classes("w-full p-4 shadow-sm"):
                    with ui.row().classes("w-full items-center justify-between gap-2"):
                        ui.label("Live Preview PDF").classes(
                            "text-lg font-bold text-slate-800"
                        )
                        lbl_status_preview = ui.label(
                            "Belum ada surat yang dibuat."
                        ).classes("text-xs text-slate-500")

                    iframe_preview = ui.html(
                        '<iframe src="/preview_pdf/preview.pdf" width="100%" '
                        'height="650px" style="border:1px solid #e2e8f0; '
                        'border-radius:8px"></iframe>'
                    ).classes("w-full")

                    def segarkan_preview(path: Path | None = None, nama_file: str | None = None):
                        if path is not None:
                            pdf_terakhir["path"] = path
                        nama = nama_file or service.NAMA_PREVIEW
                        stempel = int(time.time() * 1000)
                        iframe_preview.content = (
                            f'<iframe src="{service.url_pratinjau(nama, stempel)}" '
                            'width="100%" height="650px" '
                            'style="border:1px solid #e2e8f0; border-radius:8px"></iframe>'
                        )
                        lbl_status_preview.text = (
                            f"Menampilkan: {path.name if path else nama}"
                        )

                    def cetak_preview():
                        if not service.PATH_PREVIEW.is_file():
                            ui.notify(
                                "Belum ada surat yang dibuat. Isi form lalu klik "
                                "'Buat & Cetak Surat' terlebih dahulu.",
                                type="warning",
                            )
                            return
                        ui.navigate.to(
                            service.url_pratinjau(
                                service.NAMA_PREVIEW, int(time.time() * 1000)
                            ),
                            new_tab=True,
                        )

                    def unduh_preview():
                        path = pdf_terakhir["path"]
                        if path and path.is_file():
                            ui.download(str(path))
                        elif service.PATH_PREVIEW.is_file():
                            ui.download(str(service.PATH_PREVIEW))
                        else:
                            ui.notify("Belum ada surat yang dibuat.", type="warning")

                    with ui.row().classes("w-full justify-end gap-2 mt-2"):
                        ui.button(
                            "Cetak", icon="print", on_click=cetak_preview
                        ).props("outline")
                        ui.button(
                            "Unduh PDF", icon="download", on_click=unduh_preview
                        ).classes("bg-secondary text-white")

        # ============ Dialog periksa PDF sebelum Cetak/Unduh (arsip) ============
        pdf_aksi = {"path": None}
        dialog_aksi_pdf = ui.dialog()
        with dialog_aksi_pdf, ui.card().classes("w-full max-w-5xl p-4"):
            lbl_aksi_pdf = ui.label("Periksa PDF").classes("text-lg font-bold mb-2")
            ui.label(
                "Periksa dulu isinya, lalu cetak atau unduh."
            ).classes("text-xs text-slate-500 mb-2")
            iframe_aksi = ui.html("").classes("w-full")

            def cetak_aksi_pdf():
                if pdf_aksi["path"]:
                    ui.navigate.to(
                        service.url_pratinjau(
                            pdf_aksi["path"].name, int(time.time() * 1000)
                        ),
                        new_tab=True,
                    )

            def unduh_aksi_pdf():
                if pdf_aksi["path"] and pdf_aksi["path"].is_file():
                    ui.download(str(pdf_aksi["path"]))
                else:
                    ui.notify("File PDF tidak ditemukan.", type="warning")

            with ui.row().classes("w-full justify-end gap-2 mt-2"):
                ui.button("Batal", on_click=dialog_aksi_pdf.close).props("flat")
                ui.button("Cetak", icon="print", on_click=cetak_aksi_pdf).props("outline")
                ui.button(
                    "Unduh PDF", icon="download", on_click=unduh_aksi_pdf
                ).classes("bg-secondary text-white")

        def buka_aksi_pdf(path: Path):
            pdf_aksi["path"] = path
            stempel = int(time.time() * 1000)
            iframe_aksi.content = (
                f'<iframe src="{service.url_pratinjau(path.name, stempel)}" '
                'width="100%" height="65vh" '
                'style="border:1px solid #e2e8f0; border-radius:8px"></iframe>'
            )
            lbl_aksi_pdf.text = f"Periksa PDF: {path.name}"
            dialog_aksi_pdf.open()

        # ================= Arsip Surat Keluar (di bawah) =================
        with ui.card().classes("w-full p-4 shadow-sm"):
            with ui.row().classes("w-full items-center gap-3 flex-wrap"):
                ui.label("Arsip Surat Keluar").classes(
                    "text-lg font-bold text-slate-800 mr-2"
                )
                ui.select(
                    ["Semua"] + [item["label"] for item in daftar_tpl],
                    label="Jenis Surat",
                    value="Semua",
                    on_change=lambda e: (
                        state.update(
                            {
                                "filter_jenis": "Semua"
                                if e.value == "Semua"
                                else next(
                                    k for k, v in label_template.items() if v == e.value
                                )
                            }
                        ),
                        muat_arsip(),
                    ),
                ).props("outlined dense").classes("w-60")
                ui.input(
                    placeholder="Cari nomor / nama / NIK / keperluan...",
                    on_change=lambda e: (
                        state.update({"cari": e.value or ""}), muat_arsip()
                    ),
                ).props("outlined dense clearable").classes("w-72")

            tabel_arsip = ui.table(
                columns=[
                    {"name": "nomor_surat", "label": "Nomor Surat", "field": "nomor_surat", "sortable": True},
                    {"name": "jenis_surat", "label": "Jenis", "field": "jenis_surat", "align": "left"},
                    {"name": "tanggal_surat", "label": "Tanggal", "field": "tanggal_surat", "sortable": True},
                    {"name": "nama_pemohon", "label": "Nama Pemohon", "field": "nama_pemohon"},
                    {"name": "keperluan", "label": "Keperluan", "field": "keperluan"},
                    {"name": "aksi", "label": "Aksi", "field": "aksi", "align": "center"},
                ],
                rows=[],
                row_key="id",
                pagination=15,
            ).classes("w-full shadow-sm")

            tabel_arsip.add_slot(
                "body-cell-aksi",
                """
                <q-td :props="props">
                    <q-btn flat dense round icon="visibility" color="primary" @click="$parent.$emit('lihat_surat', props.row)" />
                    <q-btn flat dense round icon="download" color="secondary" @click="$parent.$emit('unduh_surat', props.row.file_pdf)" />
                    <q-btn flat dense round icon="delete" color="negative" @click="$parent.$emit('hapus_surat', props.row)" />
                </q-td>
                """,
            )

            def lihat_surat(row: dict):
                path = Path("output/pdf") / row.get("file_pdf", "")
                if path.is_file():
                    segarkan_preview(path=path, nama_file=path.name)
                else:
                    ui.notify("File PDF tidak ditemukan.", type="warning")

            def unduh_surat(nama_file: str):
                path = Path("output/pdf") / nama_file
                if path.is_file():
                    # Tampilkan pratinjau dulu agar bisa dicek sebelum cetak/unduh
                    buka_aksi_pdf(path)
                else:
                    ui.notify("File PDF tidak ditemukan.", type="warning")

            def konfirmasi_hapus(row: dict):
                with ui.dialog() as dlg, ui.card().classes("p-5"):
                    ui.label(f"Hapus arsip surat {row['nomor_surat']}?").classes("font-bold")
                    ui.label("File PDF terkait juga akan dihapus.").classes(
                        "text-xs text-slate-500 mt-1"
                    )

                    def jalankan():
                        service.hapus_arsip(row["id"])
                        dlg.close()
                        muat_arsip()
                        ui.notify("Arsip surat berhasil dihapus.", type="positive")

                    with ui.row().classes("justify-end w-full gap-2 mt-4"):
                        ui.button("Batal", on_click=dlg.close).props("flat")
                        ui.button(
                            "Hapus", icon="delete", color="negative", on_click=jalankan
                        )
                dlg.open()

            tabel_arsip.on("lihat_surat", lambda e: lihat_surat(e.args))
            tabel_arsip.on("unduh_surat", lambda e: unduh_surat(e.args))
            tabel_arsip.on("hapus_surat", lambda e: konfirmasi_hapus(e.args))
            lbl_ringkasan = ui.label("").classes("text-xs text-slate-500")

            def muat_arsip():
                rows = service.ambil_arsip(state["filter_jenis"], state["cari"])
                for row in rows:
                    row["jenis_surat"] = label_template.get(
                        row["jenis_surat"], row["jenis_surat"]
                    )
                tabel_arsip.rows = rows
                lbl_ringkasan.text = f"Menampilkan {len(rows)} arsip surat"

            muat_arsip()
