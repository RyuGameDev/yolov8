"""Lima kelas Face Direction. Robot diam saat wajah menghadap lurus."""
import re

JUDUL = "Arah kepala"
AKSI = {"Face-Left": "2", "Face-Right": "3", "Face-Straight": "0",
        "Face-up": "1", "Face-down": "4"}


def baku(nama):
    k = re.sub("[^a-z]", "", str(nama).lower()).removeprefix("face")
    peta = {"left": "Face-Left", "right": "Face-Right", "front": "Face-Straight",
            "straight": "Face-Straight", "up": "Face-up", "down": "Face-down"}
    if k not in peta:
        raise ValueError(f"Kelas tidak dikenal {nama!r}. Gunakan Face Direction dengan 5 arah.")
    return peta[k]


def pilih_peta(nama):
    keys = list(nama)
    if len(keys) != len(AKSI) or {baku(k) for k in keys} != set(AKSI):
        raise ValueError("Model harus memuat lima kelas Face Direction.")
    return {k: AKSI[baku(k)] for k in keys}
