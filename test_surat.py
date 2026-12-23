"""Uji fungsional modul surat: penomoran, 8 template, preview, status warga."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import modules.pengaturan.model as pengaturan
import modules.warga.model as warga
from modules.surat import model as surat_model
from modules.surat import service
from modules.surat.templates import DAFTAR_TEMPLATE

NOMOR_RE = re.compile(
    r"^[0-9]{3}/RT\.[0-9]+/RW\.[0-9]+/"
    r"(XII|XI|IX|VIII|VII|VI|V|IV|III|II|I)/(19|20)[0-9]{2}$"
)

pengaturan.init_table()
warga.init_table()
surat_model.init_table()
profil = pengaturan.ambil_profil()

# --- Bersihkan sisa uji dari run sebelumnya (uji idempoten) ---
# Penomoran & jumlah arsip diuji mulai dari nol, jadi arsip lama dibersihkan.
from core.database import execute_query  # noqa: E402

execute_query("DELETE FROM arsip_surat")
execute_query(
    "DELETE FROM warga WHERE nik IN (?, ?, ?, ?)",
    (
        "3216010101900001",
        "3216010101910002",
        "3216010101920003",
        "3216010101930004",
    ),
)

# --- Seed warga uji ---
kk1 = warga.tambah_warga({
    "nomor_kk": "3216010101900001", "nik": "3216010101900001",
    "nama_lengkap": "Budi Santoso", "jenis_kelamin": "Laki-laki",
    "tempat_lahir": "Bekasi", "tanggal_lahir": "1990-08-17",
    "pekerjaan": "Karyawan", "status_dalam_keluarga": "Kepala Keluarga",
    "alamat_blok": "Blok A No. 1",
})
kk2 = warga.tambah_warga({
    "nomor_kk": "3216010101910002", "nik": "3216010101910002",
    "nama_lengkap": "Cecep Ruhiyat", "jenis_kelamin": "Laki-laki",
    "tempat_lahir": "Bekasi", "tanggal_lahir": "1991-05-20",
    "pekerjaan": "Wiraswasta", "status_dalam_keluarga": "Kepala Keluarga",
    "alamat_blok": "Blok B No. 3",
})
istri = warga.tambah_warga({
    "nomor_kk": "3216010101900001", "nik": "3216010101920003",
    "nama_lengkap": "Dewi Anggraini", "jenis_kelamin": "Perempuan",
    "tempat_lahir": "Bekasi", "tanggal_lahir": "1992-02-10",
    "status_dalam_keluarga": "Istri", "alamat_blok": "Blok A No. 1",
})
kk3 = warga.tambah_warga({
    "nomor_kk": "3216010101930004", "nik": "3216010101930004",
    "nama_lengkap": "Giman Suryana", "jenis_kelamin": "Laki-laki",
    "tempat_lahir": "Bekasi", "tanggal_lahir": "1993-11-03",
    "pekerjaan": "Petugas Keamanan", "status_dalam_keluarga": "Kepala Keluarga",
    "alamat_blok": "Blok C No. 7",
})

TANGGAL = "2026-12-21"
contoh = {
    "surat_keterangan": {
        "jenis_keterangan": "Domisili", "nama_warga": "Budi Santoso",
        "nik_warga": "3216010101900001", "alamat_warga": "Blok A No. 1",
        "keperluan": "pengajuan administrasi bank",
    },
    "izin_keramaian": {
        "nama_warga": "Cecep Ruhiyat", "nik_warga": "3216010101910002",
        "alamat_warga": "Blok B No. 3", "nama_acara": "Tahlil 7 Hari",
        "jenis_keramaian": "Pengajian", "tanggal_acara": "2026-12-25",
        "jam_acara": "19.30", "tempat_acara": "Musala Al-Ikhlas",
        "jumlah_peserta": 40,
    },
    "undangan_rapat": {
        "penerima": "Warga RT", "tanggal_rapat": "2026-12-27",
        "jam_rapat": "19.30", "tempat_rapat": "Balai Warga",
        "agenda": "Musyawarah anggaran kegiatan tahun baru",
    },
    "berita_kematian": {
        "nama_warga": "Dewi Anggraini", "nik_warga": "3216010101920003",
        "alamat_warga": "Blok A No. 1", "tanggal_meninggal": "2026-12-20",
        "jam_meninggal": "04.30", "tempat_meninggal": "RSUD Kota Bekasi",
        "penyebab": "sakit", "pelapor": "Budi Santoso",
        "hubungan": "Suami",
    },
    "pengantar_nikah": {
        "nama_pria": "Eko Prasetyo", "nik_pria": "3216010101880004",
        "tempat_lahir_pria": "Bekasi", "tanggal_lahir_pria": "1988-01-15",
        "nama_wanita": "Fitri Handayani", "nik_wanita": "3216010101900005",
        "tempat_lahir_wanita": "Bekasi", "tanggal_lahir_wanita": "1990-07-22",
        "tanggal_nikah": "2027-02-14",
        "nama_ortu_pria": "H. Sujatmi", "nama_ortu_wanita": "Hj. Sumiati",
    },
    "sktm": {
        "nama_warga": "Cecep Ruhiyat", "nik_warga": "3216010101910002",
        "alamat_warga": "Blok B No. 3", "pekerjaan": "Wiraswasta",
        "penghasilan": "1500000", "jumlah_tanggungan": 3,
        "keperluan": "beasiswa sekolah anak",
    },
    "sku": {
        "nama_warga": "Cecep Ruhiyat", "nik_warga": "3216010101910002",
        "alamat_warga": "Blok B No. 3", "nama_usaha": "Warung Kopi Cecep",
        "jenis_usaha": "Kuliner", "lokasi_usaha": "Blok B No. 3",
        "mulai_usaha": "2020", "keperluan": "pendaftaran NIB",
    },
    "surat_pindah": {
        "arah_pindah": "Pindah", "nama_warga": "Dewi Anggraini",
        "nik_warga": "3216010101920003", "alamat_warga": "Blok A No. 1",
        "alamat_tujuan": "Jl. Kenanga No. 12", "kecamatan_tujuan": "Bekasi Timur",
        "kota_tujuan": "Kota Bekasi", "jumlah_keluarga": 3,
        "alasan_pindah": "mengikuti suami",
    },
}

daftar_kode = [item["kode"] for item in DAFTAR_TEMPLATE]
assert daftar_kode == [
    "surat_keterangan", "izin_keramaian", "undangan_rapat", "berita_kematian",
    "pengantar_nikah", "sktm", "sku", "surat_pindah",
], f"Urutan template salah: {daftar_kode}"

hasil_nomor = []
for kode in daftar_kode:
    data = dict(contoh[kode])
    data["tanggal_surat"] = TANGGAL
    warga_untuk = {
        "berita_kematian": istri,      # trigger -> Meninggal
        "surat_pindah": kk2,           # trigger -> Pindah
    }.get(kode)
    hasil = service.simpan_surat(kode, data, profil, warga_id=warga_untuk)
    nomor = hasil["nomor_surat"]
    assert NOMOR_RE.match(nomor), f"Format nomor salah ({kode}): {nomor}"
    path = hasil["file_pdf"]
    assert path.is_file() and path.stat().st_size > 1500, f"PDF kosong: {path}"
    assert service.PATH_PREVIEW.is_file(), "preview.pdf tidak dibuat"
    hasil_nomor.append(nomor)
    print(f"  OK {kode:18s} -> {nomor}  ({path.stat().st_size} bytes)")

# Urutan nomor naik 001, 002, ... lintas jenis
urutan = [int(n.split("/")[0]) for n in hasil_nomor]
assert urutan == list(range(1, len(hasil_nomor) + 1)), f"Urutan tidak naik: {urutan}"

# Semua cabang formulir N1-N4
for formulir in ("N1", "N2", "N3", "N4"):
    data = dict(contoh["pengantar_nikah"])
    data.update({"formulir": formulir, "tanggal_surat": TANGGAL})
    hasil = service.simpan_surat("pengantar_nikah", data, profil)
    assert NOMOR_RE.match(hasil["nomor_surat"])
    print(f"  OK pengantar_nikah {formulir}  -> {hasil['nomor_surat']}")

# Arah pindah Datang (status kembali Aktif)
data = dict(contoh["surat_pindah"])
data.update({"arah_pindah": "Datang", "tanggal_surat": TANGGAL,
             "nama_warga": "Budi Santoso", "nik_warga": "3216010101900001"})
service.simpan_surat("surat_pindah", data, profil, warga_id=kk1)

# Validasi field wajib
try:
    service.simpan_surat("sku", {"nama_usaha": ""}, profil)
except ValueError as err:
    print(f"  OK validasi menolak: {err}")
else:
    raise AssertionError("Validasi seharusnya menolak data kosong")

# Cetak massal undangan (2 Kepala Keluarga aktif)
data = dict(contoh["undangan_rapat"])
data["tanggal_surat"] = TANGGAL
massal = service.cetak_massal_undangan(data, profil)
assert massal["jumlah"] == 2, f"Jumlah KK salah: {massal['jumlah']}"
assert massal["file_pdf"].is_file() and massal["file_pdf"].stat().st_size > 3000
print(f"  OK undangan massal  -> {massal['nomor_surat']} ({massal['jumlah']} KK)")

# Trigger status warga
cek = warga.ambil_warga_by_id(istri)
assert cek["status_warga"] == "Meninggal", f"Status istri: {cek['status_warga']}"
cek = warga.ambil_warga_by_id(kk2)
assert cek["status_warga"] == "Pindah", f"Status Cecep: {cek['status_warga']}"
cek = warga.ambil_warga_by_id(kk1)
assert cek["status_warga"] == "Aktif", f"Status KK1 (datang): {cek['status_warga']}"
print("  OK trigger status warga (Meninggal / Pindah / Aktif)")

# Pencarian & filter arsip
cari = service.ambil_arsip("Semua", "budi")
assert isinstance(cari, list) and all(
    "budi" in " ".join(
        str(r.get(k) or "") for k in ("nomor_surat", "nama_pemohon", "nik", "keperluan")
    ).lower()
    for r in cari
), "Pencarian arsip tidak akurat"
arsip_semua = service.ambil_arsip()
arsip_sktm = service.ambil_arsip("sktm")
# 8 template + N1..N4 (4) + 1 datang + 1 massal = 14
assert len(arsip_semua) == 14, f"Jumlah arsip: {len(arsip_semua)}"
print(f"  OK arsip: {len(arsip_semua)} total, {len(arsip_sktm)} SKTM, cari 'budi': {len(cari)}")

# Hapus satu arsip
id_hapus = arsip_sktm[0]["id"]
nama_file = arsip_sktm[0]["file_pdf"]
service.hapus_arsip(id_hapus)
assert not (Path("output/pdf") / nama_file).is_file()
assert service.ambil_arsip("sktm") == []
print("  OK hapus arsip + file PDF")

# Import halaman (registrasi route)
import modules.surat.page  # noqa: F401
import modules.kas.page    # noqa: F401
print("  OK import halaman surat & kas")

print("\nSEMUA UJI FUNGSIONAL LULUS")
