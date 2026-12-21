"""Fungsi kecil bersama untuk seluruh template surat."""


def v(data: dict, key: str, default: str = "-") -> str:
    nilai = data.get(key)
    return str(nilai) if nilai not in (None, "") else default


def pembukaan(pdf):
    pdf.tambah_paragraf("Dengan hormat,", rata="L")


def penutup(pdf):
    pdf.tambah_paragraf(
        "Demikian surat ini kami buat untuk dapat dipergunakan sebagaimana mestinya.",
        rata="L",
    )
