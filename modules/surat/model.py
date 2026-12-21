"""Model arsip surat yang pernah dicetak."""

import json

from core.database import execute_query, fetch_all, fetch_one


def init_table():
    execute_query(
        """
        CREATE TABLE IF NOT EXISTS surat_arsip (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            jenis TEXT NOT NULL,
            urutan INTEGER NOT NULL DEFAULT 1,
            nomor_surat TEXT NOT NULL,
            tanggal_surat TEXT NOT NULL,
            warga_id INTEGER,
            nama_warga TEXT DEFAULT '',
            nik TEXT DEFAULT '',
            data_json TEXT DEFAULT '{}',
            file_pdf TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )


def nomor_berikutnya(jenis: str, tahun: str) -> int:
    row = fetch_one(
        "SELECT COALESCE(MAX(urutan), 0) + 1 AS urutan FROM surat_arsip "
        "WHERE jenis = ? AND substr(tanggal_surat, 1, 4) = ?",
        (jenis, tahun),
    )
    return int(row["urutan"])


def tambah_surat(data: dict) -> int:
    return execute_query(
        """
        INSERT INTO surat_arsip (
            jenis, urutan, nomor_surat, tanggal_surat, warga_id,
            nama_warga, nik, data_json, file_pdf
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["jenis"],
            data["urutan"],
            data["nomor_surat"],
            data["tanggal_surat"],
            data.get("warga_id"),
            data.get("nama_warga", ""),
            data.get("nik", ""),
            json.dumps(data.get("data", {}), ensure_ascii=False),
            data["file_pdf"],
        ),
    )


def ambil_surat_by_id(surat_id: int) -> dict | None:
    row = fetch_one("SELECT * FROM surat_arsip WHERE id = ?", (surat_id,))
    if row:
        row["data"] = json.loads(row.get("data_json") or "{}")
    return row


def ambil_daftar_surat(jenis: str = "Semua", kata_kunci: str = "") -> list[dict]:
    syarat = []
    params: list = []
    if jenis and jenis != "Semua":
        syarat.append("jenis = ?")
        params.append(jenis)
    if kata_kunci.strip():
        syarat.append(
            "(LOWER(nomor_surat) LIKE ? OR LOWER(nama_warga) LIKE ? OR LOWER(nik) LIKE ?)"
        )
        kunci = f"%{kata_kunci.strip().lower()}%"
        params.extend([kunci, kunci, kunci])

    where = f"WHERE {' AND '.join(syarat)}" if syarat else ""
    return fetch_all(
        f"SELECT * FROM surat_arsip {where} ORDER BY tanggal_surat DESC, id DESC",
        tuple(params),
    )


def hapus_surat(surat_id: int):
    execute_query("DELETE FROM surat_arsip WHERE id = ?", (surat_id,))
