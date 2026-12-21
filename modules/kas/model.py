"""Model data kas dan keuangan RT."""

from core.database import execute_query, fetch_all, fetch_one


JENIS_TRANSAKSI = ("Masuk", "Keluar")

KATEGORI_MASUK = (
    "Iuran Warga",
    "Donasi",
    "Bantuan Kelurahan",
    "Hasil Kegiatan",
    "Lainnya",
)

KATEGORI_KELUAR = (
    "Kebersihan",
    "Listrik & Air",
    "Operasional",
    "Kegiatan RT",
    "Bantuan Warga",
    "Lainnya",
)


def init_table():
    """Membuat tabel transaksi kas jika belum ada."""
    execute_query(
        """
        CREATE TABLE IF NOT EXISTS kas_transaksi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT NOT NULL,
            jenis TEXT NOT NULL CHECK (jenis IN ('Masuk', 'Keluar')),
            kategori TEXT NOT NULL,
            uraian TEXT NOT NULL,
            nominal INTEGER NOT NULL CHECK (nominal >= 0),
            pihak TEXT DEFAULT '',
            petugas TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )


def tambah_transaksi(data: dict) -> int:
    return execute_query(
        """
        INSERT INTO kas_transaksi (tanggal, jenis, kategori, uraian, nominal, pihak, petugas)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["tanggal"],
            data["jenis"],
            data["kategori"],
            data["uraian"].strip(),
            int(data["nominal"]),
            data.get("pihak", "").strip(),
            data.get("petugas", "").strip(),
        ),
    )


def ubah_transaksi(transaksi_id: int, data: dict):
    execute_query(
        """
        UPDATE kas_transaksi SET
            tanggal = ?, jenis = ?, kategori = ?, uraian = ?,
            nominal = ?, pihak = ?, petugas = ?
        WHERE id = ?
        """,
        (
            data["tanggal"],
            data["jenis"],
            data["kategori"],
            data["uraian"].strip(),
            int(data["nominal"]),
            data.get("pihak", "").strip(),
            data.get("petugas", "").strip(),
            transaksi_id,
        ),
    )


def hapus_transaksi(transaksi_id: int):
    execute_query("DELETE FROM kas_transaksi WHERE id = ?", (transaksi_id,))


def ambil_transaksi_by_id(transaksi_id: int) -> dict | None:
    return fetch_one("SELECT * FROM kas_transaksi WHERE id = ?", (transaksi_id,))


def ambil_daftar_transaksi(
    bulan: str = "",
    jenis: str = "Semua",
    kata_kunci: str = "",
) -> list[dict]:
    """Mengambil transaksi dengan filter bulan (YYYY-MM), jenis, dan teks."""
    syarat = []
    params: list = []

    if bulan and bulan != "Semua":
        syarat.append("substr(tanggal, 1, 7) = ?")
        params.append(bulan)
    if jenis in JENIS_TRANSAKSI:
        syarat.append("jenis = ?")
        params.append(jenis)
    if kata_kunci.strip():
        syarat.append("(LOWER(uraian) LIKE ? OR LOWER(kategori) LIKE ? OR LOWER(pihak) LIKE ?)")
        kunci = f"%{kata_kunci.strip().lower()}%"
        params.extend([kunci, kunci, kunci])

    where = f"WHERE {' AND '.join(syarat)}" if syarat else ""
    return fetch_all(
        f"SELECT * FROM kas_transaksi {where} ORDER BY tanggal DESC, id DESC",
        tuple(params),
    )


def hitung_ringkasan(bulan: str = "") -> dict:
    """Saldo keseluruhan dan ringkasan pemasukan/pengeluaran pada suatu bulan."""
    total_masuk = fetch_one(
        "SELECT COALESCE(SUM(nominal), 0) AS jumlah FROM kas_transaksi WHERE jenis = 'Masuk'"
    )["jumlah"]
    total_keluar = fetch_one(
        "SELECT COALESCE(SUM(nominal), 0) AS jumlah FROM kas_transaksi WHERE jenis = 'Keluar'"
    )["jumlah"]

    bulan_masuk = 0
    bulan_keluar = 0
    if bulan and bulan != "Semua":
        bulan_masuk = fetch_one(
            "SELECT COALESCE(SUM(nominal), 0) AS jumlah FROM kas_transaksi "
            "WHERE jenis = 'Masuk' AND substr(tanggal, 1, 7) = ?",
            (bulan,),
        )["jumlah"]
        bulan_keluar = fetch_one(
            "SELECT COALESCE(SUM(nominal), 0) AS jumlah FROM kas_transaksi "
            "WHERE jenis = 'Keluar' AND substr(tanggal, 1, 7) = ?",
            (bulan,),
        )["jumlah"]

    return {
        "saldo": int(total_masuk) - int(total_keluar),
        "total_masuk": int(total_masuk),
        "total_keluar": int(total_keluar),
        "bulan_masuk": int(bulan_masuk),
        "bulan_keluar": int(bulan_keluar),
        "jumlah_transaksi": fetch_one("SELECT COUNT(*) AS jumlah FROM kas_transaksi")["jumlah"],
    }


def daftar_bulan_tersedia() -> list[str]:
    hasil = fetch_all(
        "SELECT DISTINCT substr(tanggal, 1, 7) AS bulan FROM kas_transaksi "
        "WHERE tanggal IS NOT NULL AND tanggal != '' ORDER BY bulan DESC"
    )
    return [row["bulan"] for row in hasil if row["bulan"]]
