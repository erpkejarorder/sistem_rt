"""Identitas build aplikasi — UBAH FILE INI SEBELUM MEMBUAT .EXE.

Kegunaan:
1. NAMA_APLIKASI : nama yang tampil di header aplikasi & judul tab browser.
2. PROFIL_KUNCI  : opsional — mengunci data RT (kop surat PDF, dashboard,
                   penomoran, form Pengaturan) supaya satu build .exe hanya
                   cocok untuk satu RT dan tidak bisa dijual ke RT lain.

KEBIJAKAN BUILD TRIAL (keputusan pemilik):
- Pakai WATERMARK PDF (MODE_TRIAL = True di core/pdf_base.py)
- KUNCI HANYA NAMA APLIKASI ini (header + judul tab; tidak ada field
  pengaturannya di menu Pengaturan, jadi pengguna tidak bisa mengganti)
- TIDAK mengunci data profil (PROFIL_KUNCI = {}) — semua bebas diubah
  lewat menu Pengaturan.

STATUS SAAT INI: PROFIL_KUNCI = {} (TIDAK ADA YANG DIKUNCI).
- Dashboard, kop surat, dan menu Pengaturan memakai data dari database
  (menu Pengaturan bisa diubah bebas oleh pengguna).
- NAMA_APLIKASI tetap tampil di header & judul tab.

Cara mengunci (untuk build yang dijual ke RT tertentu), isi mis.:
    PROFIL_KUNCI = {
        "nomor_rt": "003",
        "nomor_rw": "005",
        "kelurahan": "Melati Jaya",
        "kecamatan": "Bekasi Utara",
        "kota_kabupaten": "Kota Bekasi",
        "alamat_sekretariat": "Perum Melati Blok C No. 7",
        "nama_ketua_rt": "Budi Santoso",
        "nama_sekretaris": "Andi Wijaya",
        "nomor_hp_rt": "081234567890",
    }
Kunci yang diisi akan menimpa data Pengaturan (field-nya dinonaktifkan);
kunci yang tidak diisi tetap bisa diubah seperti biasa.
"""

# Nama aplikasi di header & judul tab browser
NAMA_APLIKASI = "SISTEM RT MELATI JAYA"

# Profil RT yang DIKUNCI pada build ini ({} = tidak ada yang dikunci)
PROFIL_KUNCI: dict[str, str] = {}
