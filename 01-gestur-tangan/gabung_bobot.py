"""Rata-ratakan bobot tiga YOLOv8n yang dimulai dari model yang sama."""
import argparse
from pathlib import Path

from lingkungan import ROOT
from latih_fokus import KELAS


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--awal", type=Path, default=ROOT / "model/awal/best.pt")
    p.add_argument("--fokus", type=Path, default=ROOT / "runs/fokus_cpu/weights/last.pt")
    p.add_argument("--penuh", type=Path, default=ROOT / "runs/fokus_penuh/weights/best.pt")
    p.add_argument("--output", type=Path, default=ROOT / "model/gabungan/best.pt")
    args = p.parse_args()
    if args.output.exists():
        p.error("Pilih nama berkas baru. Model yang sudah ada dipertahankan.")
    import torch
    from ultralytics import YOLO
    torch.set_num_threads(2)
    models = [YOLO(str(q)) for q in (args.awal, args.fokus, args.penuh)]
    if not all(list(y.names.values()) == KELAS for y in models):
        p.error("Model harus memiliki kelas Hand Gesture hg2 dengan urutan yang sama.")
    a, b, c = [m.model.state_dict() for m in models]
    if not (a.keys() == b.keys() == c.keys()):
        p.error("Arsitektur ketiga model harus identik.")
    with torch.no_grad():
        for key, x in c.items():
            if x.is_floating_point():
                x.lerp_((a[key]+b[key])*0.5, 0.5)
    model = models[-1]
    model.ckpt = {k: v for k, v in model.ckpt.items() if k in ("train_args", "version", "license", "docs")}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    model.save(args.output)
    print("Bobot gabungan disimpan di", args.output)


if __name__ == "__main__":
    main()
