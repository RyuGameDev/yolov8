"""Baca foto angka dari ZIP asli. Pembagian ditetapkan sebelum pemodelan."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from lingkungan import ROOT
import cv2
import numpy as np

URL = "https://codeload.github.com/ardamavi/Sign-Language-Digits-Dataset/zip/4b09433ef9d5c60602e8805bb54b8aa2428527f8"
SHA = "b002e3b3819b5ec270d3d424ef8c7d9b66372cb6b8f92fbfe3a258abb3b3ccb0"


def subset(urutan):
    if urutan < 5350:
        return "latih"
    if urutan < 5675:
        return "validasi"
    return "uji"


def foto(path, bagian):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("SHA-256 tidak cocok dengan ZIP sumber yang digunakan.")
    with ZipFile(path) as z:
        files = sorted((int(Path(n).stem.split('_')[-1]), int(Path(n).parent.name), n)
                       for n in z.namelist() if '/Dataset/' in n and n.lower().endswith('.jpg'))
        if len(files) != 2062 or len(set(x[0] for x in files)) != len(files):
            raise ValueError("Jumlah berkas atau ID tidak sesuai eksperimen.")
        for urutan, angka, nama in files:
            split = subset(urutan)
            if split in bagian:
                gambar = cv2.imdecode(np.frombuffer(z.read(nama), np.uint8), cv2.IMREAD_COLOR)
                if gambar is None:
                    raise ValueError(nama)
                yield split, urutan, angka, gambar
