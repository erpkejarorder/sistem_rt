from datetime import datetime
import io
from pathlib import Path
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from core.database import fetch_one
from modules.warga.model import tambah_warga

KOLOM_EXCEL = [
    ("nomor_kk", "Nomor KK"),
    ("nik", "NIK"),
    ("nama_lengkap", "Nama Lengkap"),
    ("jenis_kelamin", "Jenis Kelamin"),
    ("tempat_lahir", "Tempat Lahir"),
    ("tanggal_lahir", "Tanggal Lahir (YYYY-MM-DD)"),
    ("agama", "Agama"),
    ("pekerjaan", "Pekerjaan"),
    ("status_perkawinan", "Status Perkawinan"),
    ("status_dalam_keluarga", "Status Keluarga"),
    ("alamat_blok", "Alamat / Blok"),
    ("nomor_hp", "Nomor HP"),
    ("status_warga", "Status Warga"),
    ("keterangan_khusus", "Keterangan Khusus"),
]


def export_warga_ke_excel(daftar_warga: list[dict]) -> Path:
    """Mengekspor daftar warga ke file .xlsx dengan format tabel rapi."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Data Warga RT"

    header_fill = PatternFill(start_color="1E40AF", end_color="1E40AF", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")

    ws.append(["No"] + [label for _, label in KOLOM_EXCEL])
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for idx, warga in enumerate(daftar_warga, start=1):
        baris = [idx] + [warga.get(key, "") for key, _ in KOLOM_EXCEL]
        ws.append(baris)

    for col in ws.columns:
        panjang_maks = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(panjang_maks + 4, 35)

    waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = Path(f"output/excel/data_warga_{waktu}.xlsx")
    file_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(file_path)
    return file_path


def buat_template_import_excel() -> Path:
    """Membuat file contoh Excel untuk memudahkan pengisian data massal."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Template Import Warga"

    ws.append([label for _, label in KOLOM_EXCEL])
    for cell in ws[1]:
        cell.font = Font(bold=True)

    ws.append([
        "3275010101900001",
        "3275011505880002",
        "Ahmad Fauzi",
        "Laki-laki",
        "Bekasi",
        "1988-05-15",
        "Islam",
        "Karyawan Swasta",
        "Kawin",
        "Kepala Keluarga",
        "Blok B2 No. 10",
        "081299887766",
        "Aktif",
        "",
    ])

    file_path = Path("output/excel/template_import_warga.xlsx")
    file_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(file_path)
    return file_path


def _bersihkan_teks(val) -> str:
    if val is None:
        return ""
    teks = str(val).strip()
    return teks[:-2] if teks.endswith(".0") else teks


def import_warga_dari_excel(file_bytes: bytes) -> tuple[int, int]:
    """Membaca file .xlsx upload dan menyimpan ke SQLite. Mengembalikan (berhasil, dilewati)."""
    wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True)
    ws = wb.active

    berhasil = 0
    dilewati = 0

    for row in ws.iter_rows(min_row=2, values_only=True):
        # Pastikan panjang baris minimal 14 elemen agar tidak IndexError
        baris = list(row) + [None] * max(0, 14 - len(row))

        nik = _bersihkan_teks(baris[1])
        nama = _bersihkan_teks(baris[2])
        if not nik or not nama:
            continue

        if fetch_one("SELECT id FROM warga WHERE nik = ?", (nik,)):
            dilewati += 1
            continue

        tgl_raw = baris[5]
        if isinstance(tgl_raw, datetime):
            tgl_str = tgl_raw.strftime("%Y-%m-%d")
        else:
            tgl_str = _bersihkan_teks(tgl_raw)[:10]

        data = {
            "nomor_kk": _bersihkan_teks(baris[0]),
            "nik": nik,
            "nama_lengkap": nama,
            "jenis_kelamin": _bersihkan_teks(baris[3]) or "Laki-laki",
            "tempat_lahir": _bersihkan_teks(baris[4]),
            "tanggal_lahir": tgl_str,
            "agama": _bersihkan_teks(baris[6]) or "Islam",
            "pekerjaan": _bersihkan_teks(baris[7]),
            "status_perkawinan": _bersihkan_teks(baris[8]) or "Kawin",
            "status_dalam_keluarga": _bersihkan_teks(baris[9]) or "Kepala Keluarga",
            "alamat_blok": _bersihkan_teks(baris[10]),
            "nomor_hp": _bersihkan_teks(baris[11]),
            "status_warga": _bersihkan_teks(baris[12]) or "Aktif",
            "keterangan_khusus": _bersihkan_teks(baris[13]),
        }
        tambah_warga(data)
        berhasil += 1

    return berhasil, dilewati
