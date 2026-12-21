"""Surat pengantar nikah (permohonan ke KUA)."""

from ._helper import pembukaan, penutup, v

KODE = "pengantar_nikah"
LABEL = "Pengantar Nikah"
JUDUL = "Surat Pengantar Nikah"
KODE_SURAT = "PN"

FIELDS = [
    {"key": "nama_pria", "label": "Nama Calon Suami", "type": "text", "required": True},
    {"key": "nik_pria", "label": "NIK Calon Suami", "type": "text", "required": True},
    {"key": "tempat_lahir_pria", "label": "Tempat Lahir Calon Suami", "type": "text"},
    {"key": "tanggal_lahir_pria", "label": "Tanggal Lahir Calon Suami (YYYY-MM-DD)", "type": "text"},
    {"key": "nama_wanita", "label": "Nama Calon Istri", "type": "text", "required": True},
    {"key": "nik_wanita", "label": "NIK Calon Istri", "type": "text", "required": True},
    {"key": "tempat_lahir_wanita", "label": "Tempat Lahir Calon Istri", "type": "text"},
    {"key": "tanggal_lahir_wanita", "label": "Tanggal Lahir Calon Istri (YYYY-MM-DD)", "type": "text"},
    {"key": "tanggal_nikah", "label": "Rencana Tanggal Nikah (YYYY-MM-DD)", "type": "text"},
    {"key": "keterangan", "label": "Keterangan Tambahan", "type": "textarea"},
]


def isi(pdf, data: dict, profil: dict):
    pembukaan(pdf)
    pdf.tambah_paragraf(
        "Kami yang bertanda tangan di bawah ini menerangkan bahwa pasangan berikut "
        "adalah warga wilayah kami yang akan melangsungkan pernikahan:"
    )
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Calon Suami", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.tambah_baris_data("Nama", v(data, "nama_pria"))
    pdf.tambah_baris_data("NIK", v(data, "nik_pria"))
    pdf.tambah_baris_data("Tempat / Tgl Lahir", f"{v(data, 'tempat_lahir_pria')}, {v(data, 'tanggal_lahir_pria')}")
    pdf.ln(2)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Calon Istri", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.tambah_baris_data("Nama", v(data, "nama_wanita"))
    pdf.tambah_baris_data("NIK", v(data, "nik_wanita"))
    pdf.tambah_baris_data("Tempat / Tgl Lahir", f"{v(data, 'tempat_lahir_wanita')}, {v(data, 'tanggal_lahir_wanita')}")
    pdf.ln(3)

    pdf.tambah_paragraf(
        f"Rencana pelaksanaan pernikahan pada tanggal {v(data, 'tanggal_nikah')}. "
        "Kami menyatakan tidak ada halangan pernikahan sesuai dengan data yang kami miliki."
    )
    if data.get("keterangan"):
        pdf.tambah_paragraf(f"Keterangan: {v(data, 'keterangan')}")
    pdf.tambah_paragraf(
        "Surat pengantar ini kami berikan untuk dipergunakan pada Kantor Urusan Agama "
        f"Kecamatan {profil.get('kecamatan', '-')}."
    )
    penutup(pdf)
    pdf.tambah_ttd_bersama(data["tanggal_indonesia"])
