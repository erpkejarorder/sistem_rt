"""Undangan rapat warga RT."""

from ._helper import pembukaan, penutup, v

KODE = "undangan_rapat"
LABEL = "Undangan Rapat"
JUDUL = "Undangan Rapat Warga"
KODE_SURAT = "UR"

FIELDS = [
    {"key": "penerima", "label": "Penerima Undangan", "type": "text", "value": "Warga RT", "required": True},
    {"key": "tanggal_rapat", "label": "Tanggal Rapat (YYYY-MM-DD)", "type": "text", "required": True},
    {"key": "jam_rapat", "label": "Jam Rapat", "type": "text", "required": True},
    {"key": "tempat_rapat", "label": "Tempat Rapat", "type": "text", "required": True},
    {"key": "agenda", "label": "Agenda Rapat", "type": "textarea", "required": True},
    {"key": "keterangan", "label": "Keterangan Tambahan", "type": "textarea"},
]


def isi(pdf, data: dict, profil: dict):
    pembukaan(pdf)
    if data.get("nomor_urut"):
        pdf.tambah_paragraf(
            f"Cetak massal - Kepala Keluarga ke-{data['nomor_urut']}.",
            rata="L",
        )
    pdf.tambah_paragraf(
        f"Dengan hormat, kami mengundang {v(data, 'penerima')} untuk menghadiri rapat "
        f"di wilayah RT {profil.get('nomor_rt', '001')} / RW {profil.get('nomor_rw', '001')}."
    )
    pdf.tambah_baris_data("Hari / Tanggal", v(data, "tanggal_rapat"))
    pdf.tambah_baris_data("Jam", v(data, "jam_rapat"))
    pdf.tambah_baris_data("Tempat", v(data, "tempat_rapat"))
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Agenda Rapat:", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 6, v(data, "agenda"), align="L", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    if data.get("keterangan"):
        pdf.tambah_paragraf(f"Keterangan: {v(data, 'keterangan')}")
    pdf.tambah_paragraf(
        "Kehadiran Bapak/Ibu sangat kami harapkan. Atas perhatian dan kehadirannya kami ucapkan terima kasih."
    )
    penutup(pdf)
    pdf.tambah_ttd_ketua(data["tanggal_indonesia"])
