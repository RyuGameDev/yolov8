"""Gerakan robot mengikuti nama kelas Hand Gesture v2, bukan posisi indeks."""
import re

JUDUL = "Gestur tangan"
# Nilai di sini adalah byte ASCII yang sudah didukung Robot.ino.
V2 = {
    "stop": "0", "thumbsup": "1", "left": "2", "right": "3",
    "thumbsdown": "4", "up": "0", "down": "0",
}


def pilih_peta(nama):
    nama = {str(k) for k in nama}
    norm = {s: re.sub("[^a-z]", "", s.lower()) for s in nama}
    if set(norm.values()) == set(V2) and len(nama) == 7:
        return {s: V2[k] for s, k in norm.items()}
    raise ValueError("Model tidak cocok. Gunakan model hasil latih Hand Gesture v2.")
