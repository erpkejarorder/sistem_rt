"""Daftar template surat yang tersedia di modul surat."""

from . import (
    berita_kematian,
    izin_keramaian,
    pengantar_nikah,
    sktm,
    sku,
    surat_keterangan,
    surat_pindah,
    undangan_rapat,
)

SEMUA_TEMPLATE = (
    surat_keterangan,
    sktm,
    sku,
    surat_pindah,
    berita_kematian,
    pengantar_nikah,
    izin_keramaian,
    undangan_rapat,
)

TEMPLATE_MAP = {mod.KODE: mod for mod in SEMUA_TEMPLATE}

DAFTAR_TEMPLATE = [
    {
        "kode": mod.KODE,
        "label": mod.LABEL,
        "judul": mod.JUDUL,
        "kode_surat": mod.KODE_SURAT,
    }
    for mod in SEMUA_TEMPLATE
]


def ambil_template(kode: str):
    return TEMPLATE_MAP.get(kode)
