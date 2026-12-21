"""Surat keterangan pindah / datang domisili warga."""

from ._helper import pembukaan, penutup, v

KODE = "surat_pindah"
LABEL = "Surat Keterangan Pindah / Datang"
JUDUL = "Surat Keterangan Pindah / Datang Domisili"
KODE_SURAT = "SP"

FIELDS = [
    {
        "key": "arah_pindah",
        "label": "Arah Pindah",
        "type": "select",
        "options": ["Pindah", "Datang"],
        "value": "Pindah",
    },
    {"key": "nama_warga", "label": "Nama Lengkap", "type": "text", "required": True},
    {"key": "nik_warga", "label": "NIK", "type": "text", "required": True},
    {"key": "alamat_warga", "label": "Alamat Asal / Blok", "type": "text"},
    {"key": "alamat_tujuan", "label": "Alamat Tujuan", "type": "text", "required": True},
    {"key": "kecamatan_tujuan", "label": "Kecamatan Tujuan", "type": "text"},
    {"key": "kota_tujuan", "label": "Kota / Kabupaten Tujuan", "type": "text"},
    {"key": "jumlah_keluarga", "label": "Jumlah Anggota Keluarga", "type": "number"},
    {"key": "alasan_pindah", "label": "Alasan Pindah", "type": "text"},
]


def judul_untuk(data: dict) -> str:
    return f"Surat Keterangan {data.get('arah_pindah') or 'Pindah'} Domisili"


def status_warga_akhir(data: dict) -> str:
    """Status warga setelah surat dicetak: Datang membuat warga aktif kembali."""
    return "Aktif" if data.get("arah_pindah") == "Datang" else "Pindah"


def isi(pdf, data: dict, profil: dict):
    arah = data.get("arah_pindah") or "Pindah"
    pembukaan(pdf)

    if arah == "Datang":
        pdf.tambah_paragraf(
            "Dengan hormat, kami menerangkan bahwa orang berikut telah datang "
            "dan menetap di wilayah RT kami:"
        )
    else:
        pdf.tambah_paragraf("Dengan hormat, kami menerangkan bahwa:")

    pdf.tambah_baris_data("Nama", v(data, "nama_warga"))
    pdf.tambah_baris_data("NIK", v(data, "nik_warga"))
    pdf.tambah_baris_data("Alamat Asal", v(data, "alamat_warga"))
    pdf.tambah_baris_data("Jumlah Keluarga", f"{v(data, 'jumlah_keluarga')} orang")
    pdf.ln(3)

    if arah == "Datang":
        pdf.tambah_paragraf(
            "Orang tersebut beserta keluarganya berasal dari alamat tersebut di atas "
            "dan telah menetap di alamat tujuan berikut:"
        )
    else:
        pdf.tambah_paragraf(
            "Orang tersebut beserta keluarganya adalah warga RT "
            f"{profil.get('nomor_rt', '001')} / RW {profil.get('nomor_rw', '001')}, "
            f"Kelurahan {profil.get('kelurahan', '-')}, dan akan pindah domisili ke:"
        )

    pdf.tambah_baris_data("Alamat Tujuan", v(data, "alamat_tujuan"))
    pdf.tambah_baris_data("Kecamatan", v(data, "kecamatan_tujuan"))
    pdf.tambah_baris_data("Kota / Kabupaten", v(data, "kota_tujuan"))
    pdf.tambah_baris_data("Alasan", v(data, "alasan_pindah"))
    pdf.ln(3)

    if arah == "Datang":
        pdf.tambah_paragraf(
            "Demikian surat keterangan datang ini kami buat untuk keperluan "
            "administrasi di wilayah RT/RW kami."
        )
    else:
        pdf.tambah_paragraf(
            "Demikian surat keterangan pindah ini kami buat untuk menjadi pertimbangan "
            "di tempat domisili yang baru."
        )
    penutup(pdf)
    pdf.tambah_ttd_ketua(data["tanggal_indonesia"])
