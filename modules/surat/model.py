"""Model arsip surat keluar RT (tabel `arsip_surat`)."""

import json

from core.database import execute_query, fetch_all, fetch_one

TABEL = "arsip_surat"


def _ada_tabel(nama: str) -> bool:
    return bool(
        fetch_one(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?",
            (nama,),
        )
    )


def init_table():
    """Membuat tabel arsip_surat serta migrasi tabel lama (surat_arsip) bila ada."""
    # --- Migrasi dari versi lama (surat_arsip) sebelum tabel baru dibuat ---
    if _ada_tabel("surat_arsip"):
        if not _ada_tabel(TABEL):
            execute_query(f"ALTER TABLE surat_arsip RENAME TO {TABEL}")
        else:
            execute_query(
                f"""
                INSERT INTO {TABEL} (
                    nomor_surat, jenis_surat, warga_id, nama_pemohon, keperluan,
                    tanggal_surat, urutan, nik, data_json, file_pdf
                )
                SELECT nomor_surat, COALESCE(jenis, ''), warga_id,
                       COALESCE(nama_warga, ''), '', tanggal_surat, urutan,
                       COALESCE(nik, ''), COALESCE(data_json, '{{}}'), file_pdf
                FROM surat_arsip
                """
            )
            execute_query("DROP TABLE surat_arsip")

    execute_query(
        """
        CREATE TABLE IF NOT EXISTS arsip_surat (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nomor_surat TEXT NOT NULL,
            jenis_surat TEXT NOT NULL,
            warga_id INTEGER,
            nama_pemohon TEXT DEFAULT '',
            keperluan TEXT DEFAULT '',
            tanggal_surat TEXT NOT NULL,
            urutan INTEGER NOT NULL DEFAULT 1,
            nik TEXT DEFAULT '',
            data_json TEXT DEFAULT '{}',
            file_pdf TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    kolom = {row["name"] for row in fetch_all(f"PRAGMA table_info({TABEL})")}
    for nama, definisi in (
        ("jenis_surat", "TEXT DEFAULT ''"),
        ("nama_pemohon", "TEXT DEFAULT ''"),
        ("keperluan", "TEXT DEFAULT ''"),
    ):
        if nama not in kolom:
            execute_query(f"ALTER TABLE {TABEL} ADD COLUMN {nama} {definisi}")
            kolom.add(nama)

    # Salin isi kolom lama ke nama kolom baru
    if "jenis" in kolom:
        execute_query(
            f"UPDATE {TABEL} SET jenis_surat = COALESCE(jenis, '') "
            "WHERE jenis_surat = ''"
        )
    if "nama_warga" in kolom:
        execute_query(
            f"UPDATE {TABEL} SET nama_pemohon = COALESCE(nama_warga, '') "
            "WHERE nama_pemohon = ''"
        )


def nomor_berikutnya(tahun: str) -> int:
    """Urutan surat berikutnya untuk tahun berjalan (lintas jenis surat)."""
    row = fetch_one(
        f"SELECT COALESCE(MAX(urutan), 0) + 1 AS urutan FROM {TABEL} "
        "WHERE substr(tanggal_surat, 1, 4) = ?",
        (tahun,),
    )
    return int(row["urutan"])


def tambah_surat(data: dict) -> int:
    """Menyimpan satu riwayat surat keluar ke tabel arsip_surat."""
    return execute_query(
        f"""
        INSERT INTO {TABEL} (
            nomor_surat, jenis_surat, warga_id, nama_pemohon, keperluan,
            tanggal_surat, urutan, nik, data_json, file_pdf
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["nomor_surat"],
            data["jenis_surat"],
            data.get("warga_id"),
            data.get("nama_pemohon", ""),
            data.get("keperluan", ""),
            data["tanggal_surat"],
            data.get("urutan", 1),
            data.get("nik", ""),
            json.dumps(data.get("data", {}), ensure_ascii=False),
            data["file_pdf"],
        ),
    )


def ambil_surat_by_id(surat_id: int) -> dict | None:
    row = fetch_one(f"SELECT * FROM {TABEL} WHERE id = ?", (surat_id,))
    if row:
        row["data"] = json.loads(row.get("data_json") or "{}")
    return row


def ambil_daftar_surat(jenis: str = "Semua", kata_kunci: str = "") -> list[dict]:
    """Mengambil riwayat surat (arsip) dengan filter jenis & pencarian teks."""
    syarat = []
    params: list = []
    if jenis and jenis != "Semua":
        syarat.append("jenis_surat = ?")
        params.append(jenis)
    if kata_kunci.strip():
        syarat.append(
            "(LOWER(nomor_surat) LIKE ? OR LOWER(nama_pemohon) LIKE ? "
            "OR LOWER(nik) LIKE ? OR LOWER(keperluan) LIKE ?)"
        )
        kunci = f"%{kata_kunci.strip().lower()}%"
        params.extend([kunci, kunci, kunci, kunci])

    where = f"WHERE {' AND '.join(syarat)}" if syarat else ""
    return fetch_all(
        f"SELECT * FROM {TABEL} {where} ORDER BY tanggal_surat DESC, id DESC",
        tuple(params),
    )


def hapus_surat(surat_id: int):
    execute_query(f"DELETE FROM {TABEL} WHERE id = ?", (surat_id,))
