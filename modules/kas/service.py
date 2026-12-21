"""Layanan ekspor dan cetak laporan kas RT."""

from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

from core.pdf_base import SuratRTBase

BULAN = (
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
)


def format_rupiah(nilai) -> str:
    return f"Rp {int(nilai or 0):,}".replace(",", ".")


def label_periode(bulan: str) -> str:
    if not bulan or bulan == "Semua":
        return "Seluruh Periode"
    try:
        tahun, nomor = bulan.split("-")
        return f"{BULAN[int(nomor) - 1]} {tahun}"
    except (ValueError, IndexError):
        return bulan


def _tanggal_pendek(tanggal: str) -> str:
    try:
        tahun, bulan, hari = tanggal.split("-")
        return f"{hari}-{bulan}-{tahun}"
    except (ValueError, AttributeError):
        return tanggal or "-"


def _potong(teks: str, panjang: int) -> str:
    teks = str(teks or "")
    return teks if len(teks) <= panjang else teks[: panjang - 3] + "..."


def export_kas_ke_excel(
    daftar_transaksi: list[dict],
    ringkasan: dict,
    bulan: str = "Semua",
) -> Path:
    wb = openpyxl.Workbook()

    header_fill = PatternFill(start_color="1E40AF", end_color="1E40AF", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")

    ws = wb.active
    ws.title = "Transaksi Kas"
    ws.append(["No", "Tanggal", "Jenis", "Kategori", "Uraian", "Pihak", "Petugas", "Nominal (Rp)"])
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for idx, trx in enumerate(daftar_transaksi, start=1):
        ws.append([
            idx,
            trx.get("tanggal", ""),
            trx.get("jenis", ""),
            trx.get("kategori", ""),
            trx.get("uraian", ""),
            trx.get("pihak", ""),
            trx.get("petugas", ""),
            int(trx.get("nominal") or 0),
        ])
        ws.cell(row=idx + 1, column=8).number_format = "#,##0"

    for kolom, lebar in zip("ABCDEFGH", (6, 14, 10, 20, 42, 22, 18, 16)):
        ws.column_dimensions[kolom].width = lebar
    ws.freeze_panes = "A2"

    ringkasan_ws = wb.create_sheet("Ringkasan")
    ringkasan_ws.append(["Ringkasan Kas RT", ""])
    ringkasan_ws["A1"].font = Font(bold=True, size=14)
    ringkasan_ws.append(["Periode", label_periode(bulan)])
    ringkasan_ws.append(["Total Pemasukan (semua)", ringkasan["total_masuk"]])
    ringkasan_ws.append(["Total Pengeluaran (semua)", ringkasan["total_keluar"]])
    ringkasan_ws.append(["Saldo Keseluruhan", ringkasan["saldo"]])
    ringkasan_ws.append(["Pemasukan Periode Ini", ringkasan["bulan_masuk"]])
    ringkasan_ws.append(["Pengeluaran Periode Ini", ringkasan["bulan_keluar"]])
    ringkasan_ws.append(["Jumlah Transaksi (semua)", ringkasan["jumlah_transaksi"]])
    for baris in range(3, 9):
        ringkasan_ws.cell(row=baris, column=2).number_format = "#,##0"
        ringkasan_ws.cell(row=baris, column=1).font = Font(bold=True)
    ringkasan_ws.column_dimensions["A"].width = 30
    ringkasan_ws.column_dimensions["B"].width = 24

    waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
    tujuan = Path(f"output/excel/laporan_kas_{waktu}.xlsx")
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    wb.save(tujuan)
    return tujuan


class LaporanKasPDF(SuratRTBase):
    """PDF laporan keuangan memakai kop surat RT yang sama dengan modul surat."""

    def buat(
        self,
        daftar_transaksi: list[dict],
        ringkasan: dict,
        bulan: str,
        nomor_laporan: str,
    ):
        self.add_page()
        self.tambah_judul_surat("Laporan Keuangan Kas RT", nomor_laporan)

        self.tambah_baris_data("Periode", label_periode(bulan))
        self.tambah_baris_data("Saldo Keseluruhan", format_rupiah(ringkasan["saldo"]))
        self.tambah_baris_data(
            "Pemasukan / Pengeluaran periode ini",
            f"{format_rupiah(ringkasan['bulan_masuk'])} / {format_rupiah(ringkasan['bulan_keluar'])}",
        )
        self.ln(4)

        lebar = (10, 24, 34, 55, 23, 24)
        judul = ("No", "Tanggal", "Kategori", "Uraian", "Masuk", "Keluar")

        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(30, 64, 175)
        self.set_text_color(255, 255, 255)
        for h, w in zip(judul, lebar):
            self.cell(w, 7, h, border=1, align="C", fill=True)
        self.ln(7)
        self.set_text_color(0, 0, 0)
        self.set_font("Helvetica", "", 9)

        for idx, trx in enumerate(daftar_transaksi, start=1):
            if self.get_y() > 260:
                self.add_page()
                self.set_font("Helvetica", "B", 9)
                self.set_fill_color(30, 64, 175)
                self.set_text_color(255, 255, 255)
                for h, w in zip(judul, lebar):
                    self.cell(w, 7, h, border=1, align="C", fill=True)
                self.ln(7)
                self.set_text_color(0, 0, 0)
                self.set_font("Helvetica", "", 9)

            nilai = format_rupiah(trx.get("nominal", 0))
            baris = (
                str(idx),
                _tanggal_pendek(trx.get("tanggal", "")),
                _potong(trx.get("kategori", ""), 24),
                _potong(trx.get("uraian", ""), 38),
                nilai if trx.get("jenis") == "Masuk" else "-",
                nilai if trx.get("jenis") == "Keluar" else "-",
            )
            for i, (teks, w) in enumerate(zip(baris, lebar)):
                rata = "L" if i in (2, 3) else ("C" if i < 2 else "R")
                self.cell(w, 6, teks, border=1, align=rata)
            self.ln(6)

        self.ln(6)
        self.tambah_ttd_ketua(
            f"{datetime.now().day} {BULAN[datetime.now().month - 1]} {datetime.now().year}"
        )


def cetak_laporan_kas(
    daftar_transaksi: list[dict],
    ringkasan: dict,
    bulan: str,
    profil: dict,
) -> Path:
    waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
    nomor = f"{waktu[0:8]}/RT/KAS"
    pdf = LaporanKasPDF(profil)
    pdf.buat(daftar_transaksi, ringkasan, bulan, nomor)

    tujuan = Path(f"output/pdf/laporan_kas_{waktu}.pdf")
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(tujuan))
    return tujuan
