"""Ambil 21 titik tangan dengan dua model MediaPipe dari OpenCV Zoo."""
from lingkungan import ROOT
from dataclasses import dataclass
import cv2
import numpy as np

cv2.setNumThreads(2)
MODEL = ROOT / "model"
ANCHOR = np.array([((x+.5)*192/s, (y+.5)*192/s)
                   for s, k in ((24, 2), (12, 6))
                   for y in range(s) for x in range(s) for _ in range(k)], np.float32)


def jaringan(nama):
    path = MODEL / (nama + "_mediapipe_2023feb.onnx")
    return cv2.dnn.readNetFromONNX(np.frombuffer(path.read_bytes(), dtype=np.uint8))


def hitung(net, bgr):
    net.setInput(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)[None].astype(np.float32) / 255.)
    return net.forward(net.getUnconnectedOutLayersNames())


@dataclass
class Tangan:
    status: str
    palm: float = 0.
    pose: float = 0.
    titik: np.ndarray | None = None


class Pelacak:
    def __init__(self):
        self.det = jaringan("palm_detection")
        self.landmark = jaringan("handpose_estimation")

    def baca(self, frame):
        h, w = frame.shape[:2]
        rasio = 192 / max(h, w)
        rw, rh = max(1, round(w*rasio)), max(1, round(h*rasio))
        x, y = (192-rw)//2, (192-rh)//2
        kecil = np.zeros((192, 192, 3), np.uint8)
        kecil[y:y+rh, x:x+rw] = cv2.resize(frame, (rw, rh))
        box, logits = hitung(self.det, kecil)
        score = 1 / (1 + np.exp(-np.clip(logits.ravel(), -40, 40)))
        ada = score >= .4
        if not ada.any():
            return Tangan("Tunjukkan tangan")
        reg, a, skor = box[0, ada], ANCHOR[ada], score[ada]
        rect = reg[:, :4].copy()
        rect[:, :2] += a - rect[:, 2:4] / 2
        idx = np.asarray(cv2.dnn.NMSBoxes(rect.tolist(), skor.tolist(), .399, .3)).ravel()
        if len(idx) != 1:
            return Tangan("Satu tangan saja")
        i = idx[0]
        ps = float(skor[i])
        p = (reg[i, 4:].reshape(7, 2) + a[i] - (x, y)) / rasio
        # Satu transformasi affine untuk memutar dan memotong wilayah jari.
        arah = p[2] - p[0]
        panjang = np.linalg.norm(arah)
        if panjang < 3:
            return Tangan("Dekatkan tangan", ps)
        vx, vy = arah / panjang
        rotasi = np.array([[-vy, vx], [-vx, -vy]])
        tegak = p @ rotasi.T
        bentang = np.ptp(tegak, axis=0)
        tengah = tegak.min(axis=0) + bentang * (.5, .10)
        skala = 224 / (max(bentang) * 3.)
        affine = np.column_stack((rotasi * skala, 112 - tengah * skala))
        potong = cv2.warpAffine(frame, affine, (224, 224))
        land, conf, _, _ = hitung(self.landmark, potong)
        conf = float(conf.item())
        if not np.isfinite(land).all() or not np.isfinite(conf) or conf < .40:
            return Tangan("Perlihatkan jari", ps, conf)
        lokal = land.reshape(21, 3)[:, :2]
        titik = ((lokal - 112.) / skala + tengah) @ rotasi
        return Tangan("OK", ps, conf, titik.astype(np.float32))


def fitur(titik):
    """Jarak relatif. Tidak bergantung pada posisi, ukuran atau sisi tangan."""
    skala = max(np.linalg.norm(titik[0] - titik[9]), np.linalg.norm(titik[5] - titik[17]), 1.)
    q = titik[[0, 2, 4, 5, 6, 8, 9, 10, 12, 13, 14, 16, 17, 18, 20]]
    a, b = np.triu_indices(len(q), 1)
    return (np.linalg.norm(q[a]-q[b], axis=1) / skala).astype(np.float32)
