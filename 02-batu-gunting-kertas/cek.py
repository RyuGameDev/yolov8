"""Tampilkan lingkungan proyek dan periksa pasangan data lokal."""
import argparse
import sys

from lingkungan import ROOT
from proyek import JUDUL, pilih_peta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kamera", action="store_true", help="Coba baca satu frame tanpa menyimpan")
    args = parser.parse_args()
    import torch
    import cv2
    import yaml
    from serial.tools import list_ports

    print(f"{JUDUL} | Python {sys.version.split()[0]} | PyTorch {torch.__version__}")
    print("CUDA:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "tidak aktif, pakai CPU")
    print("Port serial:", ", ".join(p.device for p in list_ports.comports()) or "tidak terdeteksi")
    data = ROOT / "dataset"
    cfg = yaml.safe_load((data / "data.yaml").read_text(encoding="utf-8"))
    print("Pemetaan:", pilih_peta(cfg["names"].values() if isinstance(cfg["names"], dict) else cfg["names"]))
    n = 0
    for split in ("train", "val", "test"):
        if split not in cfg:
            continue
        f = data / cfg[split]
        lab = f.parent / "labels" if f.name == "images" else data / "labels" / f.name
        images = {p.stem for p in f.glob("*.jpg")}
        labels = {p.stem for p in lab.glob("*.txt")}
        if not images or images != labels:
            raise SystemExit(f"Periksa pasangan gambar dan label di {split}.")
        print(f"{split} | {len(images)} pasang")
        n += len(images)
    print(f"Jumlah {n} gambar")
    print("Model demo:", "siap" if (ROOT / "model" / "best.pt").is_file() else "belum tersedia")
    if args.kamera:
        kamera = cv2.VideoCapture(0)
        try:
            print("Webcam 0:", "siap" if kamera.isOpened() and kamera.read()[0] else "tidak terbaca")
        finally:
            kamera.release()


if __name__ == "__main__":
    main()
