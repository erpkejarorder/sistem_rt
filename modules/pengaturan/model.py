import identitas
from core.database import execute_query, fetch_one


def init_table():
    query = """
    CREATE TABLE IF NOT EXISTS profil_rt (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        nomor_rt TEXT DEFAULT '001',
        nomor_rw TEXT DEFAULT '001',
        kelurahan TEXT DEFAULT 'Harapan Jaya',
        kecamatan TEXT DEFAULT 'Bekasi Utara',
        kota_kabupaten TEXT DEFAULT 'Kota Bekasi',
        alamat_sekretariat TEXT DEFAULT 'Jl. Melati Blok A No. 1',
        nama_ketua_rt TEXT DEFAULT 'Budi Santoso',
        nama_sekretaris TEXT DEFAULT 'Andi Wijaya',
        nomor_hp_rt TEXT DEFAULT '081234567890',
        wakil_ketua_rt TEXT DEFAULT '',
        bendahara_rt TEXT DEFAULT ''
    );
    """
    execute_query(query)

    # Migrasi database lama: tambah kolom pengurus bila belum ada
    for kolom in ("wakil_ketua_rt", "bendahara_rt"):
        try:
            execute_query(f"ALTER TABLE profil_rt ADD COLUMN {kolom} TEXT DEFAULT ''")
        except Exception:
            pass  # kolom sudah ada

    # Isi data bawaan jika tabel masih kosong
    if not fetch_one("SELECT id FROM profil_rt WHERE id = 1"):
        execute_query("INSERT INTO profil_rt (id) VALUES (1)")


def ambil_profil() -> dict:
    """Profil RT: data Pengaturan, lalu ditimpa oleh PROFIL_KUNCI dari build."""
    profil = fetch_one("SELECT * FROM profil_rt WHERE id = 1") or {}
    for kunci, nilai in identitas.PROFIL_KUNCI.items():
        profil[kunci] = nilai
    return profil


def simpan_profil(data: dict):
    query = """
    UPDATE profil_rt SET
        nomor_rt = ?,
        nomor_rw = ?,
        kelurahan = ?,
        kecamatan = ?,
        kota_kabupaten = ?,
        alamat_sekretariat = ?,
        nama_ketua_rt = ?,
        nama_sekretaris = ?,
        nomor_hp_rt = ?
    WHERE id = 1
    """
    params = (
        data["nomor_rt"],
        data["nomor_rw"],
        data["kelurahan"],
        data["kecamatan"],
        data["kota_kabupaten"],
        data["alamat_sekretariat"],
        data["nama_ketua_rt"],
        data["nama_sekretaris"],
        data["nomor_hp_rt"],
    )
    execute_query(query, params)
