"""Surat izin keramaian / acara warga."""

from ._helper import pembukaan, penutup, v

KODE = "izin_keramaian"
LABEL = "Izin Keramaian"
JUDUL = "Surat Izin Keramaian"
KODE_SURAT = "IK"

FIELDS = [
    {"key": "nama_warga", "label": "Nama Penanggung Jawab", "type": "text", "required": True},
    {"key": "nik_warga", "label": "NIK", "type": "text"},
    {"key": "alamat_warga", "label": "Alamat / Blok", "type": "text"},
    {"key": "nama_acara", "label": "Nama Acara", "type": "text", "required": True},
    {"key": "jenis_keramaian", "label": "Jenis Keramaian", "type": "text"},
    {"key": "tanggal_acara", "label": "Tanggal Acara (YYYY-MM-DD)", "type": "text", "required": True},
    {"key": "jam_acara", "label": "Jam Acara", "type": "text"},
    {"key": "tempat_acara", "label": "Tempat Acara", "type": "text"},
    {"key": "jumlah_peserta", "label": "Perkiraan Jumlah Peserta", "type": "number"},
    {"key": "keterangan", "label": "Keterangan Tambahan", "type": "textarea"},
]


def isi(pdf, data: dict, profil: dict):
    pembukaan(pdf)
    pdf.tambah_paragraf(
        "Dengan ini kami memberikan izin menyelenggarakan keramaian di wilayah RT "
        f"{profil.get('nomor_rt', '001')} / RW {profil.get('nomor_rw', '001')} kepada:"
    )
    pdf.tambah_baris_data("Nama", v(data, "nama_warga"))
    pdf.tambah_baris_data("NIK", v(data, "nik_warga"))
    pdf.tambah_baris_data("Alamat", v(data, "alamat_warga"))
    pdf.ln(3)
    pdf.tambah_baris_data("Nama Acara", v(data, "nama_acara"))
    pdf.tambah_baris_data("Jenis", v(data, "jenis_keramaian"))
    pdf.tambah_baris_data("Tanggal", v(data, "tanggal_acara"))
    pdf.tambah_baris_data("Jam", v(data, "jam_acara"))
    pdf.tambah_baris_data("Tempat", v(data, "tempat_acara"))
    pdf.tambah_baris_data("Jumlah Peserta", f"{v(data, 'jumlah_peserta')} orang")
    pdf.ln(3)
    pdf.tambah_paragraf(
        "Penyelenggara wajib menjaga ketertiban, keamanan, dan kenyamanan warga "
        " serta bertanggung jawab atas segala akibat yang timbul dari acara tersebut."
    )
    if data.get("keterangan"):
        pdf.tambah_paragraf(f"Keterangan: {v(data, 'keterangan')}")
    penutup(pdf)
    pdf.tambah_ttd_bersama(data["tanggal_indonesia"])
