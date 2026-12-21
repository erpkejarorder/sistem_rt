"""Layanan backup dan pemulihan database RT."""

import shutil
import sqlite3
import tempfile
from contextlib import closing
from datetime import datetime
from pathlib import Path

from core.database import DB_PATH

HEADER_SQLITE = b"SQLite format 3\x00"


def buat_backup() -> Path:
    """Menyalin database aktif ke folder data/backup."""
    if not DB_PATH.exists():
        raise FileNotFoundError("Database belum tersedia.")
    waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
    tujuan = Path(f"data/backup/backup_rt_{waktu}.db")
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(DB_PATH, tujuan)
    return tujuan


def pulihkan_backup(file_bytes: bytes) -> dict:
    """
    Memulihkan database dari file .db. Database lama dibackup terlebih dahulu.
    Mengembalikan informasi backup lama dan ukuran file yang dipulihkan.
    """
    if not file_bytes.startswith(HEADER_SQLITE):
        raise ValueError("File bukan database SQLite yang valid.")

    waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
    sementara = Path(tempfile.gettempdir()) / f"sistem_rt_pulihkan_{waktu}.db"
    sementara.write_bytes(file_bytes)

    try:
        with closing(sqlite3.connect(sementara)) as conn:
            hasil = conn.execute("PRAGMA integrity_check;").fetchone()
            if not hasil or hasil[0] != "ok":
                raise ValueError("Isi database rusak (integrity check gagal).")
            tabel = {
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table';"
                )
            }
            if not {"profil_rt", "warga"}.issubset(tabel):
                raise ValueError("File bukan database Sistem RT yang dikenal.")
    except Exception:
        sementara.unlink(missing_ok=True)
        raise

    backup_lama = None
    if DB_PATH.exists():
        backup_lama = Path(f"data/backup/backup_sebelum_restore_{waktu}.db")
        backup_lama.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(DB_PATH, backup_lama)

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(sementara, DB_PATH)
    sementara.unlink(missing_ok=True)

    return {
        "backup_lama": backup_lama,
        "ukuran": len(file_bytes),
    }
