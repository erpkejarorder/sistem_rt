"""Surat pengantar nikah: formulir N1 (permohonan), N2 & N3 (keterangan
pengantin), serta N4 (persetujuan orang tua / wali) untuk KUA."""

from ._helper import pembukaan, penutup, v

KODE = "pengantar_nikah"
LABEL = "Pengantar Nikah (N1–N4)"
JUDUL = "Surat Pengantar Nikah"
KODE_SURAT = "PN"

FIELDS = [
    {
        "key": "formulir",
        "label": "Jenis Formulir (N1–N4)",
        "type": "select",
        "options": ["N1", "N2", "N3", "N4"],
        "value": "N1",
    },
    {"key": "nama_pria", "label": "Nama Calon Suami", "type": "text", "required": True},
    {"key": "nik_pria", "label": "NIK Calon Suami", "type": "text", "required": True},
    {"key": "tempat_lahir_pria", "label": "Tempat Lahir Calon Suami", "type": "text"},
    {"key": "tanggal_lahir_pria", "label": "Tanggal Lahir Calon Suami (YYYY-MM-DD)", "type": "date"},
    {"key": "nama_wanita", "label": "Nama Calon Istri", "type": "text", "required": True},
    {"key": "nik_wanita", "label": "NIK Calon Istri", "type": "text", "required": True},
    {"key": "tempat_lahir_wanita", "label": "Tempat Lahir Calon Istri", "type": "text"},
    {"key": "tanggal_lahir_wanita", "label": "Tanggal Lahir Calon Istri (YYYY-MM-DD)", "type": "date"},
    {"key": "tanggal_nikah", "label": "Rencana Tanggal Nikah (YYYY-MM-DD)", "type": "date"},
    {"key": "nama_ortu_pria", "label": "Nama Orang Tua Calon Suami (untuk N4)", "type": "text"},
    {"key": "nama_ortu_wanita", "label": "Nama Orang Tua Calon Istri (untuk N4)", "type": "text"},
    {"key": "keterangan", "label": "Keterangan Tambahan", "type": "textarea"},
]


def judul_untuk(data: dict) -> str:
    return f"{JUDUL} Formulir {data.get('formulir') or 'N1'}"


def _blok_pria(pdf, data: dict):
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Calon Suami", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.tambah_baris_data("Nama", v(data, "nama_pria"))
    pdf.tambah_baris_data("NIK", v(data, "nik_pria"))
    pdf.tambah_baris_data(
        "Tempat / Tgl Lahir",
        f"{v(data, 'tempat_lahir_pria')}, {v(data, 'tanggal_lahir_pria')}",
    )
    pdf.ln(2)


def _blok_wanita(pdf, data: dict):
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Calon Istri", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.tambah_baris_data("Nama", v(data, "nama_wanita"))
    pdf.tambah_baris_data("NIK", v(data, "nik_wanita"))
    pdf.tambah_baris_data(
        "Tempat / Tgl Lahir",
        f"{v(data, 'tempat_lahir_wanita')}, {v(data, 'tanggal_lahir_wanita')}",
    )
    pdf.ln(2)


def isi(pdf, data: dict, profil: dict):
    formulir = data.get("formulir") or "N1"
    kecamatan = profil.get("kecamatan", "-")
    pembukaan(pdf)

    if formulir == "N1":
        # N1 — Permohonan Nikah
        pdf.tambah_paragraf(
            "Kami yang bertanda tangan di bawah ini menerangkan bahwa pasangan "
            "berikut adalah warga wilayah kami yang akan melangsungkan pernikahan:"
        )
        _blok_pria(pdf, data)
        _blok_wanita(pdf, data)
        pdf.ln(1)
        pdf.tambah_paragraf(
            f"Rencana pelaksanaan pernikahan pada tanggal {v(data, 'tanggal_nikah')}. "
            "Kami menyatakan tidak ada halangan pernikahan sesuai dengan data yang kami miliki."
        )
    elif formulir == "N2":
        # N2 — Keterangan Pengantin Pria
        pdf.tambah_paragraf(
            "Dengan ini kami menerangkan bahwa orang berikut adalah warga kami "
            "yang akan melangsungkan pernikahan:"
        )
        _blok_pria(pdf, data)
        pdf.ln(1)
        pdf.tambah_baris_data("Nama Orang Tua", v(data, "nama_ortu_pria"))
        pdf.ln(1)
        pdf.tambah_paragraf(
            f"Calon suami tersebut akan menikah dengan {v(data, 'nama_wanita')} "
            f"pada tanggal {v(data, 'tanggal_nikah')}."
        )
    elif formulir == "N3":
        # N3 — Keterangan Pengantin Wanita
        pdf.tambah_paragraf(
            "Dengan ini kami menerangkan bahwa orang berikut adalah warga kami "
            "yang akan melangsungkan pernikahan:"
        )
        _blok_wanita(pdf, data)
        pdf.ln(1)
        pdf.tambah_baris_data("Nama Orang Tua", v(data, "nama_ortu_wanita"))
        pdf.ln(1)
        pdf.tambah_paragraf(
            f"Calon istri tersebut akan menikah dengan {v(data, 'nama_pria')} "
            f"pada tanggal {v(data, 'tanggal_nikah')}."
        )
    else:
        # N4 — Persetujuan Orang Tua / Wali
        pdf.tambah_paragraf(
            "Kami yang bertanda tangan di bawah ini sebagai orang tua / wali "
            "masing-masing pihak menyatakan persetujuan atas pernikahan:"
        )
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 6, "Pihak Pria", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.tambah_baris_data("Calon Suami", v(data, "nama_pria"))
        pdf.tambah_baris_data("Orang Tua", v(data, "nama_ortu_pria"))
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 6, "Pihak Wanita", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.tambah_baris_data("Calon Istri", v(data, "nama_wanita"))
        pdf.tambah_baris_data("Orang Tua", v(data, "nama_ortu_wanita"))
        pdf.ln(2)
        pdf.tambah_paragraf(
            f"Pernikahan direncanakan pada tanggal {v(data, 'tanggal_nikah')} "
            f"di Kecamatan {kecamatan}."
        )

    if data.get("keterangan"):
        pdf.tambah_paragraf(f"Keterangan: {v(data, 'keterangan')}")
    pdf.tambah_paragraf(
        "Surat pengantar ini kami berikan untuk dipergunakan pada Kantor Urusan Agama "
        f"Kecamatan {kecamatan}."
    )
    penutup(pdf)
    pdf.tambah_ttd_bersama(data["tanggal_indonesia"])
