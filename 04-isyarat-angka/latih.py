"""Latih k-NN dari citra awal di ZIP. Model MediaPipe tetap dibekukan."""
import argparse
from collections import Counter
from pathlib import Path
from data_angka import foto
from tangan import MODEL, Pelacak, fitur
from angka import layak
import numpy as np


def simpan(data, tujuan):
    x, y = zip(*data)
    if set(y) != set(range(10)):
        raise ValueError("Kelas latih tidak lengkap.")
    if tujuan.exists():
        raise FileExistsError("Pilih --output yang belum ada agar bobot terlatih tetap aman.")
    with tujuan.open("xb") as f:
        np.savez_compressed(f, x=np.array(x, dtype=np.float32), y=np.array(y, dtype=np.uint8))
    print(len(y), "fitur tangan disimpan ke", tujuan)
    print("Jumlah contoh tiap angka", dict(sorted(Counter(y).items())))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("arsip", type=Path)
    p.add_argument("--output", type=Path, default=MODEL / "latihan.npz")
    args = p.parse_args()
    if args.output.exists():
        p.error("Nama output sudah dipakai. Pilih --output baru.")
    pelacak = Pelacak()
    data = []
    for n, (_, _, label, img) in enumerate(foto(args.arsip, ["latih"]), 1):
        tangan = pelacak.baca(img)
        if layak(tangan):
            data.append((fitur(tangan.titik), label))
        if n % 100 == 0:
            print(n, "foto diproses", flush=True)
    simpan(data, args.output)


if __name__ == "__main__":
    main()
