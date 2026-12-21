"""Berita kematian warga RT."""

from ._helper import pembukaan, penutup, v

KODE = "berita_kematian"
LABEL = "Berita Kematian"
JUDUL = "Berita Kematian"
KODE_SURAT = "BK"
STATUS_WARGA = "Meninggal"

FIELDS = [
    {"key": "nama_warga", "label": "Nama Almarhum / Almarhumah", "type": "text", "required": True},
    {"key": "nik_warga", "label": "NIK", "type": "text"},
    {"key": "tempat_lahir", "label": "Tempat Lahir", "type": "text"},
    {"key": "tanggal_lahir", "label": "Tanggal Lahir (YYYY-MM-DD)", "type": "text"},
    {"key": "jenis_kelamin", "label": "Jenis Kelamin", "type": "select", "options": ["Laki-laki", "Perempuan"]},
    {"key": "alamat_warga", "label": "Alamat / Blok", "type": "text"},
    {"key": "tanggal_meninggal", "label": "Tanggal Meninggal (YYYY-MM-DD)", "type": "text", "required": True},
    {"key": "jam_meninggal", "label": "Jam Meninggal", "type": "text"},
    {"key": "tempat_meninggal", "label": "Tempat Meninggal", "type": "text"},
    {"key": "penyebab", "label": "Penyebab Kematian", "type": "text"},
    {"key": "pelapor", "label": "Nama Pelapor", "type": "text"},
    {"key": "hubungan", "label": "Hubungan dengan Almarhum", "type": "text"},
]


def isi(pdf, data: dict, profil: dict):
    pembukaan(pdf)
    pdf.tambah_paragraf("Dengan hormat, kami sampaikan berita kematian warga RT kami:")
    pdf.tambah_baris_data("Nama", v(data, "nama_warga"))
    pdf.tambah_baris_data("NIK", v(data, "nik_warga"))
    pdf.tambah_baris_data("Tempat / Tgl Lahir", f"{v(data, 'tempat_lahir')}, {v(data, 'tanggal_lahir')}")
    pdf.tambah_baris_data("Jenis Kelamin", v(data, "jenis_kelamin"))
    pdf.tambah_baris_data("Alamat", v(data, "alamat_warga"))
    pdf.ln(3)
    pdf.tambah_paragraf(
        f"Yang bersangkutan meninggal dunia pada tanggal {v(data, 'tanggal_meninggal')} "
        f"pukul {v(data, 'jam_meninggal')} di {v(data, 'tempat_meninggal')} "
        f"dengan sebab {v(data, 'penyebab')}."
    )
    pdf.tambah_baris_data("Dilaporkan oleh", v(data, "pelapor"))
    pdf.tambah_baris_data("Hubungan", v(data, "hubungan"))
    pdf.ln(3)
    pdf.tambah_paragraf(
        f"Semoga almarhum/almarhumah mendapat tempat yang baik. Berita kematian ini "
        f"dibuat untuk keperluan administrasi dan pengurusan dokumen lebih lanjut."
    )
    penutup(pdf)
    pdf.tambah_ttd_ketua(data["tanggal_indonesia"])
