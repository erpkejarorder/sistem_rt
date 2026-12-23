"""Identitas build aplikasi — UBAH FILE INI SEBELUM MEMBUAT .EXE.

Kegunaan:
1. NAMA_APLIKASI : nama yang tampil di header aplikasi & judul tab browser.
                   Tidak ada field-nya di menu Pengaturan -> terkunci permanen.
2. PROFIL_KUNCI  : mengunci STRUKTUR kop surat, dashboard & penomoran
                   (nomor RT/RW, kelurahan, kecamatan, kota, alamat) supaya
                   satu build .exe hanya cocok untuk satu RT dan tidak bisa
                   dijual belikan ke RT lain.

Kunci yang diisi akan menimpa data Pengaturan (field-nya dinonaktifkan +
petunjuk "dikunci oleh build aplikasi"). Field yang TIDAK ada di
PROFIL_KUNCI tetap bebas diubah lewat menu Pengaturan.

YANG TIDAK DIKUNCI (bebas diisi pengguna lewat Pengaturan):
- nama_ketua_rt, nama_sekretaris, nomor_hp_rt (data pribadi penghuni)

KEBIJAKAN BUILD TRIAL:
- Watermark PDF aktif: MODE_TRIAL = True di core/pdf_base.py
  (diagonal "DOKUMEN TRIAL" + footer di setiap halaman PDF)
- Kunci: NAMA_APLIKASI + struktur kop di bawah
- Data pribadi (ketua/sekretaris/HP) tidak dikunci
"""

# Nama aplikasi di header & judul tab browser
NAMA_APLIKASI = "SISTEM RT MELATI JAYA"

# Profil RT yang DIKUNCI pada build ini (diabaikan data menu Pengaturan)
PROFIL_KUNCI: dict[str, str] = {
    "nomor_rt": "003",
    "nomor_rw": "005",
    "kelurahan": "Melati Jaya",
    "kecamatan": "Bekasi Utara",
    "kota_kabupaten": "Kota Bekasi",
    "alamat_sekretariat": "Perum Melati Blok C No. 7",
}
