"""Klasifikasi k-NN. Hanya digit 1 sampai 4 yang boleh meminta gerakan."""
from dataclasses import dataclass
from tangan import MODEL, Tangan, fitur
import numpy as np
import cv2

K = 7
MIN_SUARA = 6
BATAS_JARAK = 1.65
KODE = {1: "1", 2: "2", 3: "3", 4: "4", 5: "0"}
NAMA = {"0": "STOP", "1": "MAJU", "2": "KIRI", "3": "KANAN", "4": "MUNDUR"}


@dataclass
class Hasil:
    angka: int | None
    status: str
    suara: int = 0
    jarak: float | None = None

    @property
    def kode(self):
        return KODE.get(self.angka, "0")


def layak(t):
    return t.titik is not None and t.palm >= .50 and t.pose >= .75


class KNN:
    def __init__(self, file=MODEL/"angka.npz"):
        with np.load(file, allow_pickle=False) as data:
            self.x, self.y = data["x"], data["y"]
        if (self.x.shape != (len(self.y), 105) or self.y.ndim != 1
                or set(self.y.tolist()) != set(range(10)) or not np.isfinite(self.x).all()):
            raise ValueError("Periksa model/angka.npz.")

    def prediksi(self, t):
        if not layak(t):
            return Hasil(None, t.status if t.titik is None else "Pose kurang jelas")
        d = np.linalg.norm(self.x - fitur(t.titik), axis=1)
        idx = np.argsort(d, kind="stable")[:K]
        suara = np.bincount(self.y[idx], minlength=10)
        angka = int(np.argmax(suara))
        total = int(suara[angka])
        jarak = float(d[idx[-1]])
        if total < MIN_SUARA or jarak > BATAS_JARAK:
            return Hasil(None, "Pose belum dikenali", total, jarak)
        return Hasil(angka, "Angka " + str(angka), total, jarak)


def baca(pelacak, model, gambar):
    h, w = gambar.shape[:2]
    x, y = w//4, h//4
    luas = cv2.copyMakeBorder(gambar, y, y, x, x, cv2.BORDER_CONSTANT)
    t = pelacak.baca(luas)
    if t.titik is not None:
        t.titik -= (x, y)
    # Keputusan ganda tidak boleh dilonggarkan oleh pembacaan kedua.
    if t.status == "Satu tangan saja" or layak(t):
        return t, model.prediksi(t), "tepi"
    asli = pelacak.baca(gambar)
    return asli, model.prediksi(asli), "asli"
