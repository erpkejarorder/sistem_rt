"""Layanan pembuatan PDF, penomoran, dan pengarsipan surat RT."""

from datetime import datetime
from pathlib import Path
import re
from urllib.parse import quote

from core.pdf_base import SuratRTBase
from modules.surat import model
from modules.surat.templates import DAFTAR_TEMPLATE, ambil_template
from modules.warga.model import ubah_status_warga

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


def buat_nomor_surat(kode: str, tanggal: str, profil: dict) -> tuple[str, int]:
    tahun = tanggal[:4] if tanggal and len(tanggal) >= 4 else str(datetime.now().year)
    urutan = model.nomor_berikutnya(kode, tahun)
    rt = profil.get("nomor_rt", "001")
    tpl = ambil_template(kode)
    singkatan = tpl.KODE_SURAT if tpl else kode.upper()
    return f"{urutan:03d}/RT/{rt}/{singkatan}/{tahun}", urutan


def validasi_data(kode: str, data: dict) -> str | None:
    """Mengembalikan pesan error jika ada field wajib yang kosong."""
    tpl = ambil_template(kode)
    if not tpl:
        return "Jenis surat tidak dikenal."
    for field in tpl.FIELDS:
        if field.get("required") and not str(data.get(field["key"]) or "").strip():
            return f"Kolom '{field['label']}' wajib diisi."
    return None


def cetak_pdf(
    kode: str,
    data: dict,
    profil: dict,
    nomor_surat: str,
) -> Path:
    tpl = ambil_template(kode)
    if not tpl:
        raise ValueError("Template surat tidak ditemukan.")

    konteks = dict(data)
    konteks["nomor_surat"] = nomor_surat
    konteks["tanggal_indonesia"] = format_tanggal_indonesia(data.get("tanggal_surat", ""))

    pdf = SuratRTBase(profil)
    pdf.add_page()
    pdf.tambah_judul_surat(tpl.JUDUL, nomor_surat)
    tpl.isi(pdf, konteks, profil)

    waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
    aman = re.sub(r"[^A-Za-z0-9]+", "_", nomor_surat).strip("_")
    tujuan = Path(f"output/pdf/surat_{kode}_{aman}_{waktu}.pdf")
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(tujuan))
    return tujuan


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

    nomor_surat, urutan = buat_nomor_surat(kode, data.get("tanggal_surat", ""), profil)
    file_pdf = cetak_pdf(kode, data, profil, nomor_surat)

    surat_id = model.tambah_surat(
        {
            "jenis": kode,
            "urutan": urutan,
            "nomor_surat": nomor_surat,
            "tanggal_surat": data.get("tanggal_surat", ""),
            "warga_id": warga_id,
            "nama_warga": data.get("nama_warga", data.get("nama_pria", "")),
            "nik": data.get("nik_warga", data.get("nik_pria", "")),
            "data": data,
            "file_pdf": file_pdf.name,
        }
    )

    tpl = ambil_template(kode)
    status_baru = getattr(tpl, "STATUS_WARGA", None)
    if status_baru and warga_id:
        ubah_status_warga(warga_id, status_baru)

    return {
        "id": surat_id,
        "nomor_surat": nomor_surat,
        "file_pdf": file_pdf,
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


def url_pratinjau(nama_file: str) -> str:
    return f"/preview_pdf/{quote(nama_file)}"
