"""Fine-tune YOLOv8n lokal. Tidak membuka kamera atau port serial."""
import argparse
import os
from pathlib import Path
import shutil
import time

from lingkungan import ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", choices=("cpu", "0", "auto"), default="auto")
    parser.add_argument("--epochs", type=int)
    parser.add_argument("--imgsz", type=int)
    parser.add_argument("--batch", type=int)
    parser.add_argument("--nama", default="latihan")
    parser.add_argument("--data", type=Path, default=ROOT / "dataset" / "data.yaml")
    parser.add_argument("--freeze", type=int, help="Jumlah lapisan awal yang dibekukan")
    args = parser.parse_args()
    import torch
    import yaml
    from ultralytics import YOLO
    from proyek import pilih_peta

    device = args.device
    if device == "auto":
        device = "0" if torch.cuda.is_available() else "cpu"
    if device == "0" and not torch.cuda.is_available():
        parser.error("CUDA tidak terdeteksi. Cek PyTorch / driver atau gunakan --device cpu.")
    cpu = device == "cpu"
    if cpu:
        torch.set_num_threads(min(4, os.cpu_count() or 1))
    data = args.data.resolve()
    if not data.is_file():
        parser.error(f"Belum ada dataset di {data}. Lihat CONTEXT.md.")
    config = yaml.safe_load(data.read_text(encoding="utf-8"))
    classes = config["names"]
    pilih_peta(classes.values() if isinstance(classes, dict) else classes)
    if "download" in config or "path" in config:
        parser.error("Pakai data.yaml lokal dengan train dan val relatif terhadap folder dataset.")
    for split in ("train", "val"):
        path = (data.parent / config[split]).resolve()
        if not path.is_relative_to(data.parent) or not path.is_dir():
            parser.error(f"Folder {split} tidak ditemukan di dataset lokal.")
    if not (ROOT / "yolov8n.pt").is_file():
        parser.error("Bobot awal yolov8n.pt belum ada. Lihat CONTEXT.md.")
    if not args.nama or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for c in args.nama):
        parser.error("Nama eksperimen hanya boleh berisi huruf, angka, - dan _.")
    epochs = args.epochs if args.epochs is not None else (14 if cpu else 40)
    size = args.imgsz if args.imgsz is not None else (256 if cpu else 416)
    batch = args.batch if args.batch is not None else (8 if cpu else 4)
    freeze = args.freeze if args.freeze is not None else (10 if cpu else 0)
    if min(epochs, size, batch) < 1 or size % 32:
        parser.error("Nilai harus positif. Ukuran gambar harus kelipatan 32.")
    print(f"Device {device} | {epochs} epoch | {size}px | batch {batch} | freeze {freeze}", flush=True)
    start = time.perf_counter()
    model = YOLO(str(ROOT / "yolov8n.pt"))
    model.train(
        data=str(data), device=device, epochs=epochs, batch=batch, imgsz=size,
        project=str(ROOT / "runs"), name=args.nama, exist_ok=False,
        workers=0, cache=False, freeze=freeze, amp=not cpu, seed=42,
        optimizer="AdamW", lr0=0.0015, nbs=32, warmup_epochs=2.0,
        cos_lr=True, patience=6, plots=True,
        fliplr=0.0, flipud=0.0, degrees=4.0, scale=0.25, mosaic=0.0,
        close_mosaic=0, verbose=False,
    )
    run = Path(model.trainer.save_dir)
    best = run / "weights" / "best.pt"
    if not best.is_file():
        raise RuntimeError(f"Cek hasil latih di {run}")
    # Satu salinan praktis untuk demo. Semua percobaan tetap ada di runs/.
    target = ROOT / "model"
    target.mkdir(exist_ok=True)
    shutil.copyfile(best, target / "best.tmp")
    (target / "best.tmp").replace(target / "best.pt")
    (target / "asal.txt").write_text(str(best.relative_to(ROOT)) + "\n", encoding="utf-8")
    print(f"Waktu latih {time.perf_counter() - start:.1f} detik | Hasil {run}")
    print("Model untuk demo tersimpan di model/best.pt")


if __name__ == "__main__":
    main()
