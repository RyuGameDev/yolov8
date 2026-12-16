"""Ekspor bobot sendiri ke ONNX untuk demo Windows dengan OpenCV."""
import argparse
import json
from pathlib import Path

from lingkungan import ROOT
from proyek import pilih_peta


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", type=Path, default=ROOT / "model" / "best.pt")
    p.add_argument("--imgsz", type=int, required=True)
    p.add_argument("--rapikan", action="store_true", help="Aktifkan filter duplikat demo v2.")
    args = p.parse_args()
    import torch
    from ultralytics import YOLO
    torch.set_num_threads(2)
    model = YOLO(str(args.model))
    pilih_peta(model.names.values())
    names = [model.names[i] for i in range(len(model.names))]
    file = Path(model.export(format="onnx", imgsz=args.imgsz, batch=1, opset=17,
                             simplify=True, dynamic=False, nms=False, device="cpu"))
    # Hindari menyimpan jalur lokal data latih pada model yang dibagikan.
    import onnx
    graph = onnx.load(str(file))
    for attr in graph.metadata_props:
        if attr.key == "description":
            attr.value = "Ultralytics YOLOv8n / " + ROOT.name
    onnx.checker.check_model(graph)
    onnx.save(graph, str(file))
    file.with_suffix(".json").write_text(json.dumps(dict(imgsz=args.imgsz, names=names, rapikan=args.rapikan),
                                                   indent=2) + "\n", encoding="utf-8")
    print(file)


if __name__ == "__main__":
    main()
