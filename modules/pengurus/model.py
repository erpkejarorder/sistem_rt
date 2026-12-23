"""Model modul Struktur Pengurus RT.

4 jabatan inti (Ketua, Wakil Ketua, Sekretaris, Bendahara) disimpan di tabel
profil_rt supaya konsisten dengan yang dipakai kop surat & tanda tangan PDF.
Seksi-seksi disimpan di tabel pengurus_seksi.
"""

import identitas
from core.database import execute_query, fetch_all, fetch_one
from modules.pengaturan.model import ambil_profil

# Peta jabatan inti -> kolom di profil_rt (whitelist, aman dari SQL injection)
KOLOM_PROFIL: dict[str, str] = {
    "ketua": "nama_ketua_rt",
    "wakil": "wakil_ketua_rt",
    "sekretaris": "nama_sekretaris",
    "bendahara": "bendahara_rt",
}

LABEL_JABATAN: dict[str, str] = {
    "ketua": "Ketua RT",
    "wakil": "Wakil Ketua RT",
    "sekretaris": "Sekretaris",
    "bendahara": "Bendahara",
}


def init_table():
    # Pastikan kolom pengurus ada (aman untuk urutan pemuatan modul apa pun)
    for kolom in ("wakil_ketua_rt", "bendahara_rt"):
        try:
            execute_query(f"ALTER TABLE profil_rt ADD COLUMN {kolom} TEXT DEFAULT ''")
        except Exception:
            pass  # kolom sudah ada

    execute_query(
        """
        CREATE TABLE IF NOT EXISTS pengurus_seksi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_seksi TEXT NOT NULL,
            ketua_seksi TEXT DEFAULT '',
            urutan INTEGER DEFAULT 0
        )
        """
    )


def pengurus_inti() -> dict:
    """Ke-4 jabatan inti. Ketua & sekretaris memakai kolom yang sama dengan
    kop/tanda tangan PDF; overlay PROFIL_KUNCI tetap berlaku."""
    profil = ambil_profil()
    return {
        kode: profil.get(kolom, "") or ""
        for kode, kolom in KOLOM_PROFIL.items()
    }


def terkunci(jabatan: str) -> bool:
    """True bila jabatan ini dikunci oleh build (identitas.PROFIL_KUNCI)."""
    kolom = KOLOM_PROFIL.get(jabatan)
    return bool(kolom and kolom in identitas.PROFIL_KUNCI)


def simpan_pengurus(jabatan: str, nama: str) -> bool:
    kolom = KOLOM_PROFIL.get(jabatan)
    if not kolom:
        return False
    execute_query(f"UPDATE profil_rt SET {kolom} = ? WHERE id = 1", (nama,))
    return True


def daftar_seksi() -> list[dict]:
    return fetch_all("SELECT * FROM pengurus_seksi ORDER BY urutan, id")


def tambah_seksi(nama: str, ketua: str = "") -> None:
    terakhir = fetch_one("SELECT COALESCE(MAX(urutan), 0) AS m FROM pengurus_seksi") or {"m": 0}
    execute_query(
        "INSERT INTO pengurus_seksi (nama_seksi, ketua_seksi, urutan) VALUES (?, ?, ?)",
        (nama, ketua, int(terakhir["m"]) + 1),
    )


def ubah_seksi(seksi_id: int, nama: str, ketua: str) -> None:
    execute_query(
        "UPDATE pengurus_seksi SET nama_seksi = ?, ketua_seksi = ? WHERE id = ?",
        (nama, ketua, seksi_id),
    )


def hapus_seksi(seksi_id: int) -> None:
    execute_query("DELETE FROM pengurus_seksi WHERE id = ?", (seksi_id,))
