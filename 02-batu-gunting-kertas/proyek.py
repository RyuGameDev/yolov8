"""Gestur suit menjadi perintah ASCII yang sudah didukung Robot.ino."""
JUDUL = "Batu Gunting Kertas"
AKSI = {"rock": "1", "scissors": "2", "paper": "0"}


def pilih_peta(nama):
    if set(nama) != set(AKSI):
        raise ValueError("Model tidak cocok. Gunakan model hasil latih proyek suit.")
    return AKSI.copy()
