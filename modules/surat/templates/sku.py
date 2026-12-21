"""Surat Keterangan Usaha (SKU)."""

from ._helper import pembukaan, penutup, v

KODE = "sku"
LABEL = "Surat Keterangan Usaha"
JUDUL = "Surat Keterangan Usaha"
KODE_SURAT = "SKU"

FIELDS = [
    {"key": "nama_warga", "label": "Nama Pemilik Usaha", "type": "text", "required": True},
    {"key": "nik_warga", "label": "NIK", "type": "text", "required": True},
    {"key": "alamat_warga", "label": "Alamat / Blok", "type": "text"},
    {"key": "nama_usaha", "label": "Nama Usaha", "type": "text", "required": True},
    {"key": "jenis_usaha", "label": "Jenis Usaha", "type": "text"},
    {"key": "lokasi_usaha", "label": "Lokasi Usaha", "type": "text"},
    {"key": "mulai_usaha", "label": "Usaha Dimulai Sejak", "type": "text"},
    {"key": "keperluan", "label": "Keperluan Surat", "type": "text"},
]


def isi(pdf, data: dict, profil: dict):
    pembukaan(pdf)
    pdf.tambah_paragraf("Dengan ini kami menerangkan bahwa:")
    pdf.tambah_baris_data("Nama", v(data, "nama_warga"))
    pdf.tambah_baris_data("NIK", v(data, "nik_warga"))
    pdf.tambah_baris_data("Alamat", v(data, "alamat_warga"))
    pdf.ln(3)
    pdf.tambah_paragraf(
        f"Orang tersebut benar memiliki usaha atas nama {v(data, 'nama_usaha')} "
        f"dengan jenis usaha {v(data, 'jenis_usaha')} yang berlokasi di {v(data, 'lokasi_usaha')} "
        f"dan telah berjalan sejak {v(data, 'mulai_usaha')}."
    )
    pdf.tambah_paragraf(
        f"Usaha tersebut berada di wilayah RT {profil.get('nomor_rt', '001')} / "
        f"RW {profil.get('nomor_rw', '001')}, Kelurahan {profil.get('kelurahan', '-')}."
    )
    if data.get("keperluan"):
        pdf.tambah_paragraf(f"Surat keterangan ini dipergunakan untuk: {v(data, 'keperluan')}.")
    penutup(pdf)
    pdf.tambah_ttd_ketua(data["tanggal_indonesia"])
