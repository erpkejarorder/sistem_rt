from datetime import date, datetime
from core.database import execute_query, fetch_all, fetch_one


def init_table():
    query = """
    CREATE TABLE IF NOT EXISTS warga (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nomor_kk TEXT NOT NULL,
        nik TEXT UNIQUE NOT NULL,
        nama_lengkap TEXT NOT NULL,
        jenis_kelamin TEXT NOT NULL,
        tempat_lahir TEXT DEFAULT '',
        tanggal_lahir TEXT DEFAULT '',
        agama TEXT DEFAULT 'Islam',
        pekerjaan TEXT DEFAULT '',
        status_perkawinan TEXT DEFAULT 'Kawin',
        status_dalam_keluarga TEXT DEFAULT 'Kepala Keluarga',
        alamat_blok TEXT DEFAULT '',
        nomor_hp TEXT DEFAULT '',
        status_warga TEXT DEFAULT 'Aktif',
        keterangan_khusus TEXT DEFAULT ''
    );
    """
    execute_query(query)


def hitung_umur(tanggal_lahir_str: str) -> int | None:
    """Menghitung umur dari format YYYY-MM-DD."""
    if not tanggal_lahir_str:
        return None
    try:
        tgl_lahir = datetime.strptime(tanggal_lahir_str.strip(), "%Y-%m-%d").date()
        hari_ini = date.today()
        return hari_ini.year - tgl_lahir.year - (
            (hari_ini.month, hari_ini.day) < (tgl_lahir.month, tgl_lahir.day)
        )
    except ValueError:
        return None


def tambah_warga(data: dict) -> int:
    query = """
    INSERT INTO warga (
        nomor_kk, nik, nama_lengkap, jenis_kelamin, tempat_lahir,
        tanggal_lahir, agama, pekerjaan, status_perkawinan,
        status_dalam_keluarga, alamat_blok, nomor_hp, status_warga, keterangan_khusus
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    params = (
        data["nomor_kk"].strip(),
        data["nik"].strip(),
        data["nama_lengkap"].strip(),
        data["jenis_kelamin"],
        data.get("tempat_lahir", "").strip(),
        data.get("tanggal_lahir", "").strip(),
        data.get("agama", "Islam"),
        data.get("pekerjaan", "").strip(),
        data.get("status_perkawinan", "Kawin"),
        data.get("status_dalam_keluarga", "Kepala Keluarga"),
        data.get("alamat_blok", "").strip(),
        data.get("nomor_hp", "").strip(),
        data.get("status_warga", "Aktif"),
        data.get("keterangan_khusus", "").strip(),
    )
    return execute_query(query, params)


def ubah_warga(warga_id: int, data: dict):
    query = """
    UPDATE warga SET
        nomor_kk = ?,
        nik = ?,
        nama_lengkap = ?,
        jenis_kelamin = ?,
        tempat_lahir = ?,
        tanggal_lahir = ?,
        agama = ?,
        pekerjaan = ?,
        status_perkawinan = ?,
        status_dalam_keluarga = ?,
        alamat_blok = ?,
        nomor_hp = ?,
        status_warga = ?,
        keterangan_khusus = ?
    WHERE id = ?
    """
    params = (
        data["nomor_kk"].strip(),
        data["nik"].strip(),
        data["nama_lengkap"].strip(),
        data["jenis_kelamin"],
        data.get("tempat_lahir", "").strip(),
        data.get("tanggal_lahir", "").strip(),
        data.get("agama", "Islam"),
        data.get("pekerjaan", "").strip(),
        data.get("status_perkawinan", "Kawin"),
        data.get("status_dalam_keluarga", "Kepala Keluarga"),
        data.get("alamat_blok", "").strip(),
        data.get("nomor_hp", "").strip(),
        data.get("status_warga", "Aktif"),
        data.get("keterangan_khusus", "").strip(),
        warga_id,
    )
    execute_query(query, params)


def ubah_status_warga(warga_id: int, status_baru: str):
    """Dipakai otomatis oleh modul surat saat mencetak Surat Pindah atau Berita Kematian."""
    execute_query("UPDATE warga SET status_warga = ? WHERE id = ?", (status_baru, warga_id))


def hapus_warga(warga_id: int):
    execute_query("DELETE FROM warga WHERE id = ?", (warga_id,))


def ambil_warga_by_id(warga_id: int) -> dict | None:
    return fetch_one("SELECT * FROM warga WHERE id = ?", (warga_id,))


def ambil_daftar_warga(kata_kunci: str = "", filter_kategori: str = "Semua") -> list[dict]:
    """Mengambil data warga dengan pencarian teks & filter demografi."""
    semua = fetch_all("SELECT * FROM warga ORDER BY nomor_kk ASC, id ASC")
    hasil = []

    kunci = kata_kunci.lower().strip()
    for w in semua:
        umur = hitung_umur(w.get("tanggal_lahir", ""))
        w["umur"] = f"{umur} th" if umur is not None else "-"

        # Filter pencarian teks
        if kunci:
            gabungan = f"{w['nama_lengkap']} {w['nik']} {w['nomor_kk']} {w['alamat_blok']}".lower()
            if kunci not in gabungan:
                continue

        # Filter kategori demografi
        if filter_kategori == "Warga Aktif" and w["status_warga"] != "Aktif":
            continue
        elif filter_kategori == "Kepala Keluarga" and (
            w["status_dalam_keluarga"] != "Kepala Keluarga" or w["status_warga"] != "Aktif"
        ):
            continue
        elif filter_kategori == "Balita (< 5 Th)" and (umur is None or umur >= 5 or w["status_warga"] != "Aktif"):
            continue
        elif filter_kategori == "Lansia (>= 60 Th)" and (umur is None or umur < 60 or w["status_warga"] != "Aktif"):
            continue
        elif filter_kategori == "Pindah / Meninggal" and w["status_warga"] == "Aktif":
            continue

        hasil.append(w)

    return hasil
