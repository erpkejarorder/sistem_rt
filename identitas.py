"""Identitas build aplikasi — UBAH FILE INI SEBELUM MEMBUAT .EXE.

Kegunaan:
1. NAMA_APLIKASI : nama yang tampil di header aplikasi & judul tab browser.
2. PROFIL_KUNCI  : mengunci data RT (kop surat PDF, isi surat, penomoran)
                   supaya satu build .exe hanya cocok untuk satu RT tertentu
                   dan tidak bisa dijual belikan bebas ke RT lain.

Contoh untuk build bagi RT Melati Jaya:
    NAMA_APLIKASI = "SISTEM RT MELATI JAYA"
    PROFIL_KUNCI = {
        "nomor_rt": "003",
        "nomor_rw": "005",
        "kelurahan": "Melati Jaya",
        "kecamatan": "Bekasi Utara",
        "kota_kabupaten": "Kota Bekasi",
        "alamat_sekretariat": "Perum Melati Blok C No. 7",
        "nama_ketua_rt": "Budi Santoso",
        "nama_sekretaris": "Andi Wijaya",
    }

PROFIL_KUNCI kosong ({} atau tanpa kunci tertentu) = data diambil dari
menu Pengaturan seperti biasa (tidak dikunci).
"""

# Nama aplikasi di header & judul tab browser
NAMA_APLIKASI = "SISTEM ADMINISTRASI RT"

# Profil RT yang DIKUNCI pada build ini (diabaikan data menu Pengaturan)
PROFIL_KUNCI: dict[str, str] = {}
