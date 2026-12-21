"""Surat Keterangan Tidak Mampu (SKTM)."""

from ._helper import pembukaan, penutup, v

KODE = "sktm"
LABEL = "Surat Keterangan Tidak Mampu"
JUDUL = "Surat Keterangan Tidak Mampu"
KODE_SURAT = "SKTM"

FIELDS = [
    {"key": "nama_warga", "label": "Nama Lengkap", "type": "text", "required": True},
    {"key": "nik_warga", "label": "NIK", "type": "text", "required": True},
    {"key": "alamat_warga", "label": "Alamat / Blok", "type": "text"},
    {"key": "pekerjaan", "label": "Pekerjaan", "type": "text"},
    {"key": "penghasilan", "label": "Penghasilan per Bulan (Rp)", "type": "text"},
    {"key": "jumlah_tanggungan", "label": "Jumlah Tanggungan", "type": "number"},
    {"key": "keperluan", "label": "Keperluan Surat", "type": "text", "required": True},
]


def isi(pdf, data: dict, profil: dict):
    pembukaan(pdf)
    pdf.tambah_paragraf("Dengan ini kami menerangkan dengan sebenarnya bahwa:")
    pdf.tambah_baris_data("Nama", v(data, "nama_warga"))
    pdf.tambah_baris_data("NIK", v(data, "nik_warga"))
    pdf.tambah_baris_data("Alamat", v(data, "alamat_warga"))
    pdf.tambah_baris_data("Pekerjaan", v(data, "pekerjaan"))
    pdf.tambah_baris_data("Penghasilan", v(data, "penghasilan"))
    pdf.tambah_baris_data("Tanggungan", f"{v(data, 'jumlah_tanggungan')} orang")
    pdf.ln(3)
    pdf.tambah_paragraf(
        "Berdasarkan data dan keterangan yang kami miliki, orang tersebut termasuk "
        "warga yang kurang mampu secara ekonomi di wilayah RT "
        f"{profil.get('nomor_rt', '001')} / RW {profil.get('nomor_rw', '001')}."
    )
    pdf.tambah_paragraf(f"Surat keterangan ini digunakan untuk: {v(data, 'keperluan')}.")
    penutup(pdf)
    pdf.tambah_ttd_ketua(data["tanggal_indonesia"])
