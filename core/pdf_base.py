from pathlib import Path
from fpdf import FPDF

# ============================================================
# MODE TRIAL: semua PDF diberi watermark "DOKUMEN TRIAL".
# Untuk membuat VERSI LENGKAP (diberikan ke pembeli setelah beli),
# cukup ubah baris ini menjadi:  MODE_TRIAL = False
# ============================================================
MODE_TRIAL = True
# ============================================================

# Karakter unicode yang sering tersalin dari Word/WA -> padanan latin-1
PENGANTIAN_TEKS = {
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u2026": "...", "\u00a0": " ",
    "\u2022": "-", "\u2192": "->", "\u00b7": "-",
}


def cari_gambar_aset(nama: str) -> Path | None:
    """Mencari gambar aset di folder assets/ (mendukung .png/.jpg/.jpeg)."""
    for ekstensi in ("", ".png", ".jpg", ".jpeg"):
        kandidat = Path("assets") / f"{nama}{ekstensi}"
        if kandidat.is_file():
            return kandidat
    return None


class SuratRTBase(FPDF):
    """Template dasar PDF dengan Kop Surat RT & Blok Tanda Tangan otomatis."""

    def normalize_text(self, text: str) -> str:
        """Toleran terhadap karakter non latin-1 (font bawaan Helvetica)."""
        for lama, baru in PENGANTIAN_TEKS.items():
            text = text.replace(lama, baru)
        return (
            str(text)
            .encode(self.core_fonts_encoding, errors="replace")
            .decode(self.core_fonts_encoding)
        )

    def __init__(self, profil_rt: dict):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.profil = profil_rt
        self.set_margins(left=20, top=15, right=20)
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        """Kop surat: logo di kiri sejajar blok teks, teks center di sisa
        ruang kanan (gaya surat resmi pemerintah daerah)."""
        logo_path = cari_gambar_aset("logo_rt")
        y_awal = self.get_y()

        # Logo di kiri, lebar ~30mm, sejajar tinggi blok teks
        pakai_logo = False
        if logo_path:
            try:
                self.image(str(logo_path), x=20, y=y_awal, w=30)
                pakai_logo = True
            except Exception:
                pass  # logo rusak -> kop surat tetap dicetak tanpa logo

        # Blok teks: center di ruang kanan logo (atau penuh bila tanpa logo)
        x0 = 56 if pakai_logo else 20
        lebar = 190 - x0

        def baris(tinggi: float, teks: str, gaya: str, ukuran: float) -> None:
            self.set_font("Helvetica", gaya, ukuran)
            self.set_x(x0)
            self.cell(
                lebar, tinggi, self.normalize_text(teks),
                align="C", new_x="LMARGIN", new_y="NEXT",
            )

        kota = self.profil.get("kota_kabupaten", "KOTA BEKASI").upper()
        kecamatan = self.profil.get("kecamatan", "-").upper()
        kelurahan = self.profil.get("kelurahan", "-").upper()
        rt = self.profil.get("nomor_rt", "001")
        rw = self.profil.get("nomor_rw", "001")
        alamat = self.profil.get("alamat_sekretariat", "Sekretariat RT")

        baris(5, f"PEMERINTAH {kota}", "B", 12)
        baris(5, f"KECAMATAN {kecamatan}", "B", 12)
        baris(5, f"KELURAHAN {kelurahan}", "B", 12)
        baris(7, f"RUKUN TETANGGA {rt} / RUKUN WARGA {rw}", "B", 16)
        baris(5, f"Sekretariat: {alamat}", "", 9)

        # Garis Ganda Pembatas Kop Surat (hitam)
        y_garis = self.get_y() + 2
        self.set_line_width(0.8)
        self.line(20, y_garis, 190, y_garis)
        self.set_line_width(0.2)
        self.line(20, y_garis + 1.2, 190, y_garis + 1.2)
        self.ln(8)

    def footer(self):
        """Watermark TRIAL di setiap halaman (matikan via MODE_TRIAL)."""
        if not MODE_TRIAL:
            return

        # Watermark diagonal besar di tengah halaman
        self.set_font("Helvetica", "B", 40)
        self.set_text_color(220, 220, 220)  # abu sangat muda
        self.set_xy(15, 138)
        with self.rotation(45, x=105, y=148):
            self.cell(180, 20, "DOKUMEN TRIAL", align="C")
        self.set_text_color(0, 0, 0)

        # Baris kaki: ajakan menghubungi penyedia
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(130, 130, 130)
        self.set_y(-14)
        self.cell(
            0,
            8,
            "Dokumen trial - hubungi penyedia untuk versi lengkap.",
            align="C",
        )
        self.set_text_color(0, 0, 0)

    def tambah_judul_surat(self, judul: str, nomor_surat: str):
        self.set_font("Helvetica", "BU", 12)
        self.cell(0, 6, judul.upper(), align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 10)
        self.cell(0, 5, f"Nomor: {nomor_surat}", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(6)

    def tambah_ttd_ketua(self, tanggal_surat: str):
        self.ln(8)
        kota = self.profil.get("kota_kabupaten", "Bekasi").replace("KOTA ", "").replace("KABUPATEN ", "").title()
        rt = self.profil.get("nomor_rt", "001")
        rw = self.profil.get("nomor_rw", "001")
        nama_ketua = self.profil.get("nama_ketua_rt", "(Nama Ketua RT)")

        # Geser posisi ke kolom kanan
        self.set_x(115)
        self.set_font("Helvetica", "", 10)
        self.cell(75, 5, f"{kota}, {tanggal_surat}", align="C", new_x="LMARGIN", new_y="NEXT")

        self.set_x(115)
        self.cell(75, 5, f"Ketua RT {rt} / RW {rw}", align="C", new_x="LMARGIN", new_y="NEXT")

        # Sisipkan gambar tanda tangan/stempel jika file tersedia
        ttd_path = cari_gambar_aset("ttd_stempel")
        if ttd_path:
            try:
                self.image(str(ttd_path), x=130, y=self.get_y() + 1, w=42)
            except Exception:
                pass  # gambar rusak -> blok tanda tangan tetap dicetak

        self.ln(22)
        self.set_x(115)
        self.set_font("Helvetica", "BU", 10)
        self.cell(75, 5, nama_ketua, align="C", new_x="LMARGIN", new_y="NEXT")

    def tambah_paragraf(self, teks: str, tinggi: float = 6, rata: str = "J"):
        """Menambahkan paragraf dengan pembungkusan teks otomatis."""
        self.set_font("Helvetica", "", 11)
        self.multi_cell(0, tinggi, str(teks), align=rata, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def tambah_baris_data(self, label: str, nilai, lebar_label: float = 42, tinggi: float = 6):
        """Menambahkan baris 'Label: nilai' untuk data warga."""
        self.set_font("Helvetica", "B", 10)
        self.cell(lebar_label, tinggi, f"{label}:")
        self.set_font("Helvetica", "", 10)
        self.cell(0, tinggi, str(nilai or "-"), new_x="LMARGIN", new_y="NEXT")

    def tambah_ttd_bersama(self, tanggal_surat: str):
        """Blok tanda tangan Sekretaris dan Ketua RT dalam satu baris."""
        kota = self.profil.get("kota_kabupaten", "Bekasi").replace("KOTA ", "").replace("KABUPATEN ", "").title()
        rt = self.profil.get("nomor_rt", "001")
        rw = self.profil.get("nomor_rw", "001")
        sekretaris = self.profil.get("nama_sekretaris", "(Nama Sekretaris)")
        ketua = self.profil.get("nama_ketua_rt", "(Nama Ketua RT)")

        self.ln(8)
        self.set_font("Helvetica", "", 10)
        self.cell(85, 5, f"{kota}, {tanggal_surat}", align="C")
        self.cell(85, 5, f"{kota}, {tanggal_surat}", align="C", new_x="LMARGIN", new_y="NEXT")

        self.cell(85, 5, "Sekretaris RT", align="C")
        self.cell(85, 5, f"Ketua RT {rt} / RW {rw}", align="C", new_x="LMARGIN", new_y="NEXT")

        self.ln(20)
        self.set_font("Helvetica", "BU", 10)
        self.cell(85, 5, sekretaris, align="C")
        self.cell(85, 5, ketua, align="C", new_x="LMARGIN", new_y="NEXT")
