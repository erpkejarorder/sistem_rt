"""Halaman pembuatan surat dan arsip surat RT."""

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
    "order": 3,
}


@ui.page("/surat")
def halaman_surat():
    daftar_tpl = service.daftar_template()
    label_template = {item["kode"]: item["label"] for item in daftar_tpl}
    state = {
        "panel": "buat",
        "jenis": daftar_tpl[0]["kode"],
        "filter_jenis": "Semua",
        "cari": "",
    }
    field_inputs: dict = {}

    with frame_aplikasi("Pembuatan & Arsip Surat RT"):
        # Dialog pratinjau PDF (dipakai bersama oleh pembuatan dan arsip)
        pdf_terakhir = {"path": None}
        dialog_preview = ui.dialog()
        with dialog_preview, ui.card().classes("w-full max-w-5xl p-4"):
            ui.label("Pratinjau Surat").classes("text-lg font-bold mb-2")
            lbl_file_pdf = ui.label("").classes("text-xs text-slate-500 mb-2")
            preview_pdf = ui.html("").classes("w-full")

            def unduh_pdf():
                if pdf_terakhir["path"]:
                    ui.download(str(pdf_terakhir["path"]))
                else:
                    ui.notify("Belum ada surat yang dibuat.", type="warning")

            with ui.row().classes("w-full justify-end gap-2 mt-2"):
                ui.button("Tutup", on_click=dialog_preview.close).props("flat")
                ui.button("Unduh PDF", icon="download", on_click=unduh_pdf).classes("bg-secondary text-white")

        def tampilkan_preview(path: Path):
            pdf_terakhir["path"] = path
            preview_pdf.content = (
                f'<iframe src="{service.url_pratinjau(path.name)}" '
                'style="width:100%;height:65vh;border:1px solid #e2e8f0;border-radius:8px"></iframe>'
            )
            lbl_file_pdf.text = f"File: {path.name}"
            dialog_preview.open()

        with ui.row().classes("w-full gap-2"):
            btn_panel_buat = ui.button("Buat Surat", icon="add").props("flat")
            btn_panel_arsip = ui.button("Arsip Surat", icon="folder_open").props("flat")

        panel_buat = ui.column().classes("w-full gap-4")
        panel_arsip = ui.column().classes("w-full gap-4")

        def tampilkan(panel: str):
            state["panel"] = panel
            panel_buat.set_visibility(panel == "buat")
            panel_arsip.set_visibility(panel == "arsip")

        btn_panel_buat.on_click(lambda: tampilkan("buat"))
        btn_panel_arsip.on_click(lambda: (tampilkan("arsip"), muat_arsip()))

        # ---------------- Panel Buat Surat ----------------
        with panel_buat:
            with ui.card().classes("w-full p-5"):
                ui.label("Formulir Pembuatan Surat").classes("text-lg font-bold text-slate-800")
                ui.label("Pilih jenis surat, isi data, lalu cetak PDF. Arsip tersimpan otomatis.").classes(
                    "text-xs text-slate-500 mb-3"
                )

                with ui.row().classes("w-full gap-4 flex-wrap"):
                    pilih_jenis = ui.select(
                        {item["kode"]: item["label"] for item in daftar_tpl},
                        label="Jenis Surat",
                        value=state["jenis"],
                    ).classes("w-72")
                    warga_options = {
                        w["id"]: f"{w['nama_lengkap']} - {w['nik']}"
                        for w in ambil_daftar_warga()
                    }
                    pilih_warga = ui.select(
                        warga_options,
                        label="Ambil Data dari Warga (opsional)",
                        with_input=True,
                        clearable=True,
                    ).classes("w-80")
                    in_tanggal = ui.input(
                        "Tanggal Surat (YYYY-MM-DD)", value=date.today().isoformat()
                    ).classes("w-56")

                form_container = ui.column().classes("w-full mt-4")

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
                    data["tanggal_surat"] = in_tanggal.value or ""
                    try:
                        hasil = service.simpan_surat(
                            state["jenis"], data, ambil_profil(), pilih_warga.value
                        )
                    except Exception as err:
                        ui.notify(f"Gagal membuat surat: {err}", type="negative")
                        return
                    ui.notify(
                        f"Surat {hasil['nomor_surat']} berhasil dibuat dan diarsipkan.",
                        type="positive",
                    )
                    tampilkan_preview(hasil["file_pdf"])
                    muat_arsip()

                with ui.row().classes("w-full justify-end gap-2 mt-4"):
                    ui.button("Kosongkan Form", icon="restart_alt", on_click=lambda: bangun_formulir(state["jenis"])).props("flat")
                    ui.button(
                        "Buat & Cetak Surat",
                        icon="print",
                        on_click=proses_buat,
                    ).classes("bg-primary text-white")

                bangun_formulir(state["jenis"])

        # ---------------- Panel Arsip Surat ----------------
        with panel_arsip:
            with ui.card().classes("w-full p-4"):
                with ui.row().classes("w-full items-center gap-3 flex-wrap"):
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
                    ).props("outlined dense").classes("w-64")
                    ui.input(
                        placeholder="Cari nomor / nama / NIK...",
                        on_change=lambda e: (state.update({"cari": e.value or ""}), muat_arsip()),
                    ).props("outlined dense clearable").classes("w-72")

            tabel_arsip = ui.table(
                columns=[
                    {"name": "nomor_surat", "label": "Nomor Surat", "field": "nomor_surat", "sortable": True},
                    {"name": "jenis", "label": "Jenis", "field": "jenis", "align": "left"},
                    {"name": "tanggal_surat", "label": "Tanggal", "field": "tanggal_surat", "sortable": True},
                    {"name": "nama_warga", "label": "Nama Warga", "field": "nama_warga"},
                    {"name": "nik", "label": "NIK", "field": "nik"},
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
                    <q-btn flat dense round icon="visibility" color="primary" @click="$parent.$emit('lihat_surat', props.row.file_pdf)" />
                    <q-btn flat dense round icon="download" color="secondary" @click="$parent.$emit('unduh_surat', props.row.file_pdf)" />
                    <q-btn flat dense round icon="delete" color="negative" @click="$parent.$emit('hapus_surat', props.row)" />
                </q-td>
                """,
            )

            def lihat_surat(nama_file: str):
                path = Path("output/pdf") / nama_file
                if path.is_file():
                    tampilkan_preview(path)
                else:
                    ui.notify("File PDF tidak ditemukan.", type="warning")

            def unduh_surat(nama_file: str):
                path = Path("output/pdf") / nama_file
                if path.is_file():
                    ui.download(str(path))
                else:
                    ui.notify("File PDF tidak ditemukan.", type="warning")

            def konfirmasi_hapus(row: dict):
                with ui.dialog() as dlg, ui.card().classes("p-5"):
                    ui.label(f"Hapus arsip surat {row['nomor_surat']}?").classes("font-bold")
                    ui.label("File PDF terkait juga akan dihapus.").classes("text-xs text-slate-500 mt-1")

                    def jalankan():
                        service.hapus_arsip(row["id"])
                        dlg.close()
                        muat_arsip()
                        ui.notify("Arsip surat berhasil dihapus.", type="positive")

                    with ui.row().classes("justify-end w-full gap-2 mt-4"):
                        ui.button("Batal", on_click=dlg.close).props("flat")
                        ui.button("Hapus", icon="delete", color="negative", on_click=jalankan)
                dlg.open()

            tabel_arsip.on("lihat_surat", lambda e: lihat_surat(e.args))
            tabel_arsip.on("unduh_surat", lambda e: unduh_surat(e.args))
            tabel_arsip.on("hapus_surat", lambda e: konfirmasi_hapus(e.args))
            lbl_ringkasan = ui.label("").classes("text-xs text-slate-500")

            def muat_arsip():
                rows = service.ambil_arsip(state["filter_jenis"], state["cari"])
                for row in rows:
                    row["jenis"] = label_template.get(row["jenis"], row["jenis"])
                tabel_arsip.rows = rows
                lbl_ringkasan.text = f"Menampilkan {len(rows)} arsip surat"

            muat_arsip()

        panel_arsip.set_visibility(False)
