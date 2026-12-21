"""Layanan backup, pemulihan database, dan aset gambar (logo/tanda tangan) RT."""

import shutil
import sqlite3
import tempfile
from contextlib import closing
from datetime import datetime
from pathlib import Path

from core.database import DB_PATH

HEADER_SQLITE = b"SQLite format 3\x00"

FOLDER_ASET = Path("assets")
EKSTENSI_GAMBAR = (".png", ".jpg", ".jpeg")
# urutan varian: yang pertama ditemukan dipakai oleh kop surat PDF
ASET_LOGO = ("logo_rt.png", "logo_rt.jpg", "logo_rt.jpeg")
ASET_TTD = ("ttd_stempel.png", "ttd_stempel.jpg", "ttd_stempel.jpeg")


def _path_aset(jenis: str) -> tuple[Path, tuple[str, ...]]:
    if jenis == "logo":
        return FOLDER_ASET / ASET_LOGO[0], ASET_LOGO
    if jenis == "ttd":
        return FOLDER_ASET / ASET_TTD[0], ASET_TTD
    raise ValueError(f"Jenis aset tidak dikenal: {jenis}")


def cari_aset(jenis: str) -> Path | None:
    """Mengembalikan path gambar aset yang ada (PNG/JPG), atau None."""
    _, varian = _path_aset(jenis)
    for nama in varian:
        kandidat = FOLDER_ASET / nama
        if kandidat.is_file():
            return kandidat
    return None


def _validasi_isi_gambar(data: bytes):
    """Memastikan isi file benar-benar gambar yang bisa dibaca (Pillow)."""
    try:
        import io

        from PIL import Image
    except ImportError:  # pragma: no cover - Pillow selalu ikut terpasang via nicegui
        return
    try:
        with Image.open(io.BytesIO(data)) as gambar:
            gambar.verify()
    except Exception as err:
        raise ValueError(f"Gambar rusak atau tidak bisa dibaca ({err}).") from err


def simpan_gambar_aset(jenis: str, nama_file: str, data: bytes) -> Path:
    """Menyimpan gambar unggahan (logo / tanda tangan) ke folder assets/."""
    tujuan, varian = _path_aset(jenis)
    ekstensi = Path(nama_file or "").suffix.lower()
    if ekstensi not in EKSTENSI_GAMBAR:
        raise ValueError("Format gambar harus .png, .jpg, atau .jpeg.")
    if not data:
        raise ValueError("File kosong.")
    if not (data.startswith(b"\x89PNG") or data.startswith(b"\xff\xd8\xff")):
        raise ValueError("File bukan gambar PNG/JPEG yang valid.")
    _validasi_isi_gambar(data)

    FOLDER_ASET.mkdir(parents=True, exist_ok=True)
    # Hapus varian lain agar tidak ada logo lama yang bertahan
    for nama in varian:
        (FOLDER_ASET / nama).unlink(missing_ok=True)
    simpan = FOLDER_ASET / f"{tujuan.stem}{ekstensi}"
    simpan.write_bytes(data)
    return simpan


def hapus_gambar_aset(jenis: str) -> bool:
    """Menghapus gambar aset. Mengembalikan True bila ada yang dihapus."""
    _, varian = _path_aset(jenis)
    dihapus = False
    for nama in varian:
        kandidat = FOLDER_ASET / nama
        if kandidat.is_file():
            kandidat.unlink()
            dihapus = True
    return dihapus


def url_aset(jenis: str) -> str | None:
    """URL statis gambar aset untuk pratinjau (dengan cache-buster)."""
    path = cari_aset(jenis)
    if not path:
        return None
    stempel = int(datetime.now().timestamp() * 1000)
    return f"/assets/{path.name}?t={stempel}"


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
