"""Layanan pembuatan PDF, penomoran otomatis, dan pengarsipan surat RT."""

import re
import shutil
from datetime import date, datetime
from pathlib import Path
from urllib.parse import quote

from core.pdf_base import SuratRTBase
from modules.surat import model
from modules.surat.templates import DAFTAR_TEMPLATE, ambil_template
from modules.warga.model import ambil_daftar_warga, ubah_status_warga

# Nama file preview yang selalu disajikan di iframe halaman surat
NAMA_PREVIEW = "preview.pdf"
PATH_PREVIEW = Path("output/pdf") / NAMA_PREVIEW

BULAN_ROMAWI = (
    "", "I", "II", "III", "IV", "V", "VI",
    "VII", "VIII", "IX", "X", "XI", "XII",
)
BULAN = (
    "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
)


def daftar_template() -> list[dict]:
    return DAFTAR_TEMPLATE


def format_tanggal_indonesia(tanggal: str) -> str:
    try:
        tahun, bulan, hari = tanggal.split("-")
        return f"{int(hari)} {BULAN[int(bulan)]} {tahun}"
    except (ValueError, IndexError, AttributeError):
        return tanggal or "-"


def buat_nomor_surat(tanggal: str, profil: dict) -> tuple[str, int]:
    """Penomoran otomatis: 001/RT.{rt}/RW.{rw}/{bulan_romawi}/{tahun}."""
    tanggal = tanggal or date.today().isoformat()
    tahun = tanggal[:4] if len(tanggal) >= 4 else str(date.today().year)
    try:
        bulan = int(tanggal[5:7])
        if not 1 <= bulan <= 12:
            raise ValueError
    except (ValueError, IndexError):
        bulan = datetime.now().month

    urutan = model.nomor_berikutnya(tahun)
    rt = profil.get("nomor_rt", "001")
    rw = profil.get("nomor_rw", "001")
    return f"{urutan:03d}/RT.{rt}/RW.{rw}/{BULAN_ROMAWI[bulan]}/{tahun}", urutan


def validasi_data(kode: str, data: dict) -> str | None:
    """Mengembalikan pesan error jika ada field wajib yang kosong."""
    tpl = ambil_template(kode)
    if not tpl:
        return "Jenis surat tidak dikenal."
    for field in tpl.FIELDS:
        if field.get("required") and not str(data.get(field["key"]) or "").strip():
            return f"Kolom '{field['label']}' wajib diisi."
    return None


def _judul_surat(tpl, data: dict) -> str:
    """Judul dinamis bila template mendefinisikan judul_untuk(data)."""
    fungsi = getattr(tpl, "judul_untuk", None)
    return fungsi(dict(data)) if fungsi else tpl.JUDUL


def salin_ke_preview(file_pdf: Path) -> Path:
    """Menyalin PDF hasil cetak ke output/pdf/preview.pdf untuk live preview."""
    PATH_PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(file_pdf, PATH_PREVIEW)
    return PATH_PREVIEW


def cetak_pdf(kode: str, data: dict, profil: dict, nomor_surat: str) -> Path:
    tpl = ambil_template(kode)
    if not tpl:
        raise ValueError("Template surat tidak ditemukan.")

    konteks = dict(data)
    konteks["nomor_surat"] = nomor_surat
    konteks["tanggal_indonesia"] = format_tanggal_indonesia(
        data.get("tanggal_surat", "")
    )

    pdf = SuratRTBase(profil)
    pdf.add_page()
    pdf.tambah_judul_surat(_judul_surat(tpl, konteks), nomor_surat)
    tpl.isi(pdf, konteks, profil)

    waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
    aman = re.sub(r"[^A-Za-z0-9]+", "_", nomor_surat).strip("_")
    tujuan = Path(f"output/pdf/surat_{kode}_{aman}_{waktu}.pdf")
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(tujuan))
    salin_ke_preview(tujuan)
    return tujuan


def _tentukan_status_warga(tpl, data: dict) -> str | None:
    """Status warga setelah surat dicetak (mis. Pindah / Meninggal)."""
    fungsi = getattr(tpl, "status_warga_akhir", None)
    if fungsi:
        return fungsi(dict(data))
    return getattr(tpl, "STATUS_WARGA", None)


def simpan_surat(
    kode: str,
    data: dict,
    profil: dict,
    warga_id: int | None = None,
) -> dict:
    """Membuat PDF, menyimpan arsip, lalu memperbarui status warga bila perlu."""
    error = validasi_data(kode, data)
    if error:
        raise ValueError(error)

    data = dict(data)
    data["tanggal_surat"] = data.get("tanggal_surat") or date.today().isoformat()

    nomor_surat, urutan = buat_nomor_surat(data["tanggal_surat"], profil)
    file_pdf = cetak_pdf(kode, data, profil, nomor_surat)

    keperluan = str(
        data.get("keperluan") or data.get("agenda") or data.get("nama_acara")
        or data.get("penerima") or ""
    )
    nama_pemohon = str(
        data.get("nama_warga") or data.get("nama_pria") or data.get("penerima") or ""
    )

    surat_id = model.tambah_surat(
        {
            "jenis_surat": kode,
            "urutan": urutan,
            "nomor_surat": nomor_surat,
            "tanggal_surat": data["tanggal_surat"],
            "warga_id": warga_id,
            "nama_pemohon": nama_pemohon,
            "nik": data.get("nik_warga") or data.get("nik_pria") or "",
            "keperluan": keperluan,
            "data": data,
            "file_pdf": file_pdf.name,
        }
    )

    tpl = ambil_template(kode)
    status_baru = _tentukan_status_warga(tpl, data)
    if status_baru and warga_id:
        ubah_status_warga(warga_id, status_baru)

    return {
        "id": surat_id,
        "nomor_surat": nomor_surat,
        "file_pdf": file_pdf,
        "preview": PATH_PREVIEW,
    }


def cetak_massal_undangan(data: dict, profil: dict) -> dict:
    """Membuat satu PDF berisi undangan rapat untuk tiap Kepala Keluarga aktif."""
    kk_aktif = ambil_daftar_warga("", "Kepala Keluarga")
    if not kk_aktif:
        raise ValueError("Tidak ada Kepala Keluarga aktif untuk dicetak massal.")

    tpl = ambil_template("undangan_rapat")
    if not tpl:
        raise ValueError("Template undangan rapat tidak ditemukan.")

    data = dict(data)
    data["tanggal_surat"] = data.get("tanggal_surat") or date.today().isoformat()

    # Validasi kecuali penerima (diisi otomatis per Kepala Keluarga)
    cek = dict(data)
    cek["penerima"] = cek.get("penerima") or "Kepala Keluarga"
    error = validasi_data("undangan_rapat", cek)
    if error:
        raise ValueError(error)

    nomor_surat, urutan = buat_nomor_surat(data["tanggal_surat"], profil)
    pdf = SuratRTBase(profil)

    for i, warga in enumerate(kk_aktif, start=1):
        pdf.add_page()
        pdf.tambah_judul_surat(tpl.JUDUL, nomor_surat)
        konteks = dict(data)
        konteks["penerima"] = f"{warga['nama_lengkap']} (Kepala Keluarga)"
        konteks["alamat_warga"] = warga.get("alamat_blok", "")
        konteks["nomor_urut"] = f"{i} dari {len(kk_aktif)}"
        konteks["nomor_surat"] = nomor_surat
        konteks["tanggal_indonesia"] = format_tanggal_indonesia(
            data["tanggal_surat"]
        )
        tpl.isi(pdf, konteks, profil)

    waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
    aman = re.sub(r"[^A-Za-z0-9]+", "_", nomor_surat).strip("_")
    tujuan = Path(f"output/pdf/surat_undangan_massal_{aman}_{waktu}.pdf")
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(tujuan))
    salin_ke_preview(tujuan)

    surat_id = model.tambah_surat(
        {
            "jenis_surat": "undangan_rapat",
            "urutan": urutan,
            "nomor_surat": nomor_surat,
            "tanggal_surat": data["tanggal_surat"],
            "warga_id": None,
            "nama_pemohon": f"Cetak Massal {len(kk_aktif)} Kepala Keluarga",
            "nik": "",
            "keperluan": str(data.get("agenda") or "Undangan rapat warga"),
            "data": {**data, "massal": len(kk_aktif)},
            "file_pdf": tujuan.name,
        }
    )

    return {
        "id": surat_id,
        "nomor_surat": nomor_surat,
        "file_pdf": tujuan,
        "preview": PATH_PREVIEW,
        "jumlah": len(kk_aktif),
    }


def ambil_arsip(jenis: str = "Semua", kata_kunci: str = "") -> list[dict]:
    return model.ambil_daftar_surat(jenis, kata_kunci)


def hapus_arsip(surat_id: int):
    surat = model.ambil_surat_by_id(surat_id)
    if not surat:
        return
    file_pdf = Path("output/pdf") / surat.get("file_pdf", "")
    if file_pdf.is_file():
        try:
            file_pdf.unlink()
        except OSError:
            pass
    model.hapus_surat(surat_id)


def url_pratinjau(nama_file: str = NAMA_PREVIEW, stempel_waktu: int | None = None) -> str:
    """URL statis hasil serve route /preview_pdf (dengan cache-buster ?t=)."""
    url = f"/preview_pdf/{quote(nama_file)}"
    if stempel_waktu:
        url += f"?t={stempel_waktu}"
    return url
