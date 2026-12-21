"""Surat keterangan domisili / umum warga RT."""

from ._helper import pembukaan, penutup, v

KODE = "surat_keterangan"
LABEL = "Surat Keterangan Domisili / Umum"
JUDUL = "Surat Keterangan"
KODE_SURAT = "SK"

FIELDS = [
    {
        "key": "jenis_keterangan",
        "label": "Jenis Surat Keterangan",
        "type": "select",
        "options": ["Domisili", "Umum"],
        "value": "Domisili",
    },
    {"key": "nama_warga", "label": "Nama Lengkap", "type": "text", "required": True},
    {"key": "nik_warga", "label": "NIK", "type": "text", "required": True},
    {"key": "alamat_warga", "label": "Alamat / Blok", "type": "text"},
    {"key": "keperluan", "label": "Keperluan Surat", "type": "text", "required": True},
    {"key": "keterangan", "label": "Keterangan Tambahan", "type": "textarea"},
]


def judul_untuk(data: dict) -> str:
    return f"{JUDUL} {data.get('jenis_keterangan') or 'Umum'}"


def isi(pdf, data: dict, profil: dict):
    jenis = v(data, "jenis_keterangan", "Umum")
    pembukaan(pdf)
    pdf.tambah_paragraf("Kami yang bertanda tangan di bawah ini menerangkan bahwa:")
    pdf.tambah_baris_data("Nama", v(data, "nama_warga"))
    pdf.tambah_baris_data("NIK", v(data, "nik_warga"))
    pdf.tambah_baris_data("Alamat", v(data, "alamat_warga"))
    pdf.ln(3)
    pdf.tambah_paragraf(
        f"Orang tersebut di atas adalah benar warga RT {profil.get('nomor_rt', '001')} / "
        f"RW {profil.get('nomor_rw', '001')}, Kelurahan {profil.get('kelurahan', '-')}, "
        f"Kecamatan {profil.get('kecamatan', '-')}, {profil.get('kota_kabupaten', '-')}."
    )
    if jenis == "Domisili":
        pdf.tambah_paragraf(
            "Berdasarkan data administrasi kami, orang tersebut berdomisili "
            "di alamat tersebut di atas."
        )
    pdf.tambah_paragraf(f"Surat keterangan ini dibuat untuk keperluan: {v(data, 'keperluan')}.")
    if data.get("keterangan"):
        pdf.tambah_paragraf(f"Keterangan tambahan: {v(data, 'keterangan')}")
    penutup(pdf)
    pdf.tambah_ttd_ketua(data["tanggal_indonesia"])
