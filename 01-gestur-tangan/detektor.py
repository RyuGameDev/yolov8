"""Dua pilihan inferensi untuk bobot YOLOv8n hasil latihan yang sama."""
import json
from pathlib import Path

from proyek import pilih_peta


def saring_ganda(hasil):
    """Abaikan kotak lemah yang bertumpuk dengan deteksi kuat sekelas."""
    if len(hasil) < 2:
        return hasil
    bersih = []
    for nama, skor, box in sorted(hasil, key=lambda d: -d[1]):
        def tumpang_tindih(other):
            dx = max(0, min(box[2], other[2]) - max(box[0], other[0]))
            dy = max(0, min(box[3], other[3]) - max(box[1], other[1]))
            terkecil = min((b[2]-b[0]) * (b[3]-b[1]) for b in (box, other))
            return terkecil > 0 and dx*dy >= 0.5 * terkecil
        if skor < 0.45 and any(n == nama and s >= 0.65 and tumpang_tindih(b)
                               for n, s, b in bersih):
            continue
        bersih.append((nama, skor, box))
    return bersih


def rapikan(hasil):
    """Gabungkan kotak pada lokasi sama. Dua kelas kuat berbeda tetap ambigu."""
    bersih = []
    for nama, skor, box in sorted(hasil, key=lambda d: -d[1]):
        duplikat = False
        for n, s, other in bersih:
            dx = max(0, min(box[2], other[2]) - max(box[0], other[0]))
            dy = max(0, min(box[3], other[3]) - max(box[1], other[1]))
            a, b = [(r[2]-r[0])*(r[3]-r[1]) for r in (box, other)]
            iou = dx*dy / max(a + b - dx*dy, 1e-9)
            if n == nama and iou >= 0.4:
                duplikat = True
            elif iou >= 0.5 and s >= 0.65 and skor < 0.65 and s-skor >= 0.25:
                duplikat = True
            if duplikat:
                break
        if not duplikat:
            bersih.append((nama, skor, box))
    return bersih


class Detektor:
    def __init__(self, path, sisi=None):
        path = Path(path)
        self.onnx = path.suffix.lower() == ".onnx"
        meta = path.with_suffix(".json")
        cfg = json.loads(meta.read_text(encoding="utf-8")) if meta.exists() else {}
        self.rapikan = cfg.get("rapikan", False)
        if self.onnx:
            import cv2
            import numpy as np
            self.nama, self.sisi = cfg["names"], cfg["imgsz"]
            if sisi is not None and sisi != self.sisi:
                raise ValueError(f"Model ONNX ini memakai ukuran tetap {self.sisi}.")
            cv2.setNumThreads(2)
            self.net = cv2.dnn.readNetFromONNX(np.frombuffer(path.read_bytes(), dtype=np.uint8))
        else:
            import torch
            from ultralytics import YOLO
            torch.set_num_threads(2)
            self.net = YOLO(str(path))
            self.nama = [self.net.names[i] for i in range(len(self.net.names))]
            self.sisi = sisi or 256
        self.peta = pilih_peta(self.nama)

    def prediksi(self, frame):
        hasil = self.mentah(frame)
        return rapikan(hasil) if self.rapikan else hasil

    def mentah(self, frame):
        if self.onnx:
            return self._opencv(frame)
        r = self.net.predict(frame, imgsz=self.sisi, rect=False, conf=0.25,
                             iou=0.7, verbose=False)[0]
        return [(self.nama[int(k)], skor, box) for k, skor, box in zip(
            r.boxes.cls.tolist(), r.boxes.conf.tolist(), r.boxes.xyxy.tolist())]

    def _opencv(self, frame):
        import cv2
        import numpy as np
        h, w = frame.shape[:2]
        skala = self.sisi / max(h, w)
        dw, dh = round(w * skala), round(h * skala)
        x, y = (self.sisi - dw) // 2, (self.sisi - dh) // 2
        input_img = np.full((self.sisi, self.sisi, 3), 114, dtype=np.uint8)
        input_img[y:y+dh, x:x+dw] = cv2.resize(frame, (dw, dh))
        self.net.setInput(cv2.dnn.blobFromImage(input_img, 1/255, swapRB=True))
        hasil = self.net.forward()[0].T
        if hasil.shape[1] != 4 + len(self.nama):
            raise ValueError("Gunakan ekspor YOLOv8 deteksi tanpa NMS.")
        kelas = hasil[:, 4:].argmax(axis=1)
        skor = hasil[:, 4:].max(axis=1)
        ambil = skor >= 0.25
        if not ambil.any():
            return []
        kelas, skor = kelas[ambil], skor[ambil]
        box = hasil[ambil, :4].copy()
        box[:, :2] -= box[:, 2:] / 2
        idx = cv2.dnn.NMSBoxesBatched(box.tolist(), skor.tolist(), kelas.tolist(), 0.25, 0.7)
        daftar = []
        for i in np.asarray(idx).flatten():
            a, b, lebar, tinggi = box[i]
            kotak = [max(0, (a-x)/skala), max(0, (b-y)/skala),
                     min(w, (a+lebar-x)/skala), min(h, (b+tinggi-y)/skala)]
            daftar.append((self.nama[kelas[i]], float(skor[i]), kotak))
        return daftar
