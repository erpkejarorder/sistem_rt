# Sistem Administrasi RT

Aplikasi administrasi Rukun Tetangga (RT) yang berjalan **offline** di komputer/HP
pengurus RT. Dibangun dengan **Python + NiceGUI** (tampilan web lokal), **SQLite**
(database satu file), **FPDF2** (surat PDF), dan **OpenPyXL** (Excel).

> Status saat ini: **MODE TRIAL** — semua PDF keluar bertanda *DOKUMEN TRIAL*
> (lihat [Mode Trial & Versi Lengkap](#mode-trial--versi-lengkap)).

---

## Fitur

| Menu | Isi |
|---|---|
| **Dashboard** | Ringkasan warga aktif, kartu keluarga, saldo kas, surat bulan ini, akses cepat |
| **Data Warga & KK** | CRUD warga, pencarian & filter demografi, import/export Excel |
| **Cetak Surat RT** | 8 jenis surat (Keterangan Domisili/Umum, Izin Keramaian, Undangan Rapat + cetak massal KK, Berita Kematian, Pengantar Nikah N1–N4, SKTM, SKU, Pindah/Datang) + live preview + arsip surat keluar |
| **Kas & Keuangan** | Kas masuk/keluar, ringkasan saldo, export Excel, cetak laporan kas (PDF berpreview) |
| **Struktur Pengurus** | Kartu Ketua RT, Wakil Ketua, Sekretaris, Bendahara + kelola seksi-seksi (tambah/edit/hapus) |
| **Pengaturan & Backup** | Identitas RT/pengurus, ganti **logo & tanda tangan PDF**, backup/restore database |

---

## Yang Mana Contoh/Dummy, Yang Mana Untuk Pengguna Sebenarnya?

### 🟡 Masih contoh / dummy (WAJIB diganti saat dipakai sungguhan)

| Item | Kondisi contoh | Cara mengganti |
|---|---|---|
| **Identitas RT** | RT `001` / RW `001`, Kelurahan **Harapan Jaya**, Kec. Bekasi Utara, Kota Bekasi, Sekretariat "Jl. Melati Blok A No. 1" | Menu **Pengaturan** → *Identitas Wilayah & Pengurus RT* → Simpan |
| **Nama pengurus** | Ketua: **Budi Santoso**, Sekretaris: **Andi Wijaya**, HP `081234567890` | Menu **Pengaturan** (yang ini dipakai di tanda tangan semua PDF) |
| **Logo & stempel** | Belum ada file (PDF tanpa logo) | Menu **Pengaturan** → kartu *Logo & Tanda Tangan PDF* → unggah PNG/JPG |
| **Data warga** | **Kosong** — database baru dibuat saat pertama dijalankan | Menu **Data Warga & KK** → Tambah Warga / Import Excel |
| **Data kas** | Kosong | Menu **Kas & Keuangan** → Tambah Transaksi |
| **Watermark PDF** | Semua PDF bertanda *"DOKUMEN TRIAL – hubungi penyedia"* | Lihat [Mode Trial](#mode-trial--versi-lengkap) |
| **Nama aplikasi & kunci kop** | Header "SISTEM ADMINISTRASI RT", profil bebas diubah | File `identitas.py` (dikunci per-build, lihat di bawah) |
| **File backup** `data/backup/*.db` | Contoh backup bawaan repo | Boleh dihapus; buat backup baru lewat menu Pengaturan |

> Tidak ada data warga/surat/kas palsu yang ikut terpasang — yang tercatat di
> database hanyalah **default profil RT** di atas (bawaan skema database).

### 🟢 Sudah "sebenarnya" untuk pengguna

- Seluruh alur kerja: tambah warga → cetak surat (preview dulu) → arsip → kas → backup.
- Backup & restore database (file `.db`).
- Penomoran surat otomatis `001/RT.001/RW.001/XII/2026`.
- Logo/TTD unggahan dipakai otomatis di semua PDF berikutnya.

---

## Cara Menjalankan (untuk pengguna)

**Prasyarat:** Python 3.11 atau lebih baru.

```bash
# 1. Ambil kode terbaru
git pull origin main

# 2. Install dependensi (sekali saja)
pip install -r requirements.txt

# 3. Jalankan aplikasi
python main.py
```

- Browser **otomatis terbuka** ke `http://localhost:8081`.
- Jika tidak terbuka, buka manual alamat tersebut.
- Database (`data/database_rt.db`) dibuat otomatis saat pertama jalan.
- **Backup rutin:** menu Pengaturan → *Backup & Unduh Database*.

### Menjalankan uji fungsi

```bash
python test_surat.py
```

---

## Mode Trial & Versi Lengkap

Dikendalikan **satu baris** di `core/pdf_base.py`:

```python
MODE_TRIAL = True    # trial: semua PDF berwatermark "DOKUMEN TRIAL"
MODE_TRIAL = False   # versi lengkap: PDF bersih (untuk pembeli yang sudah beli)
```

Alur distribusi ke pengguna RT lain:

1. Bangun `.exe` dari kode dengan `MODE_TRIAL = True` → pengguna download/install,
   semua fitur jalan, tetapi semua PDF berwatermark.
2. Pengguna **membeli** → bangun ulang dengan `MODE_TRIAL = False` → berikan
   "versi sebenarnya" (PDF bersih).

### Mengunci identitas RT per-build (anti jual beli)

Sebelum membangun `.exe`, edit **`identitas.py`** di root:

```python
NAMA_APLIKASI = "SISTEM RT MELATI JAYA"   # nama di header & judul tab

PROFIL_KUNCI = {                          # mengunci kop surat & isi surat PDF
    "nomor_rt": "003",
    "nomor_rw": "005",
    "kelurahan": "Melati Jaya",
    "nama_ketua_rt": "Budi Santoso",
    # ... field yang dimasukkan di sini TIDAK bisa diubah lewat menu Pengaturan
}
```

Akibatnya satu build hanya cocok untuk satu RT — tidak bisa dipakai ulang untuk RT lain.

---

## Struktur Folder

```text
sistem_rt/
├── main.py                  # auto-loader modul + server NiceGUI (port 8081)
├── identitas.py             # NAMA_APLIKASI & PROFIL_KUNCI per-build (trial/versi jual)
├── test_surat.py            # uji fungsi modul surat
├── requirements.txt
├── core/                    # database, layout, dasar PDF (kop/TTD/watermark)
├── modules/                 # plug-and-play: dashboard, warga, surat, kas, pengaturan
├── assets/                  # logo_rt.* & ttd_stempel.* (unggahan via Pengaturan)
├── data/                    # database_rt.db, backup/, lisensi/ID (bila ada)
└── output/                  # pdf/ (preview & arsip), excel/
```

Setiap folder di `modules/` yang punya `model.py` (`init_table()`) dan `page.py`
(`MENU_INFO` + `@ui.page`) otomatis dimuat — modul baru cukup ditambahkan folder baru.

---

## Catatan Teknis

- **Port:** `8081`. Ganti di `main.py` bila bentrok.
- **PDF preview:** semua PDF bisa dicek dulu di iframe/preview sebelum cetak/unduh.
- **Dependensi:** `nicegui`, `fpdf2`, `openpyxl` (lihat `requirements.txt`).
- **Build `.exe` Windows:** PyInstaller harus dijalankan di Windows (atau via
  GitHub Actions `windows-latest`); set `identitas.py` dan `MODE_TRIAL` dulu,
  baru build.
