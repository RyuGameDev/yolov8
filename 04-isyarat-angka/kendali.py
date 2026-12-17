"""Pemisahan klasifikasi satu frame dan pemicu motor BNU."""
import time


class Pengaman:
    """Tiga frame telapak terbuka memberi izin untuk satu perintah."""
    def __init__(self):
        self.reset()

    def reset(self):
        self.siap = False
        self.angka = None
        self.ulang = 0
        self.mulai = self.netral = self.terakhir = None

    def langkah(self, angka, waktu):
        if (self.terakhir is not None and waktu - self.terakhir > 1.0
                or self.siap and waktu - self.netral > 5):
            self.reset()
        self.terakhir = waktu
        if angka not in (1, 2, 3, 4, 5):
            self.angka = None
            self.ulang = 0
            if self.siap and waktu - self.netral > 1.0:
                self.reset()
            return "0"
        if angka != self.angka:
            self.angka = angka
            self.mulai = waktu
            self.ulang = 0
        self.ulang += 1
        if self.ulang >= 3 and waktu - self.mulai >= .25:
            if angka == 5:
                self.siap = True
                self.netral = waktu
            elif self.siap:
                self.reset()
                return str(angka)
        return "0"


def pulsa(port, kode):
    """Firmware dosen memakai 0 untuk berhenti. Jangan kirim 5 sebagai STOP."""
    try:
        if kode in ("1", "2", "3", "4"):
            port.write(kode.encode("ascii"))
            time.sleep(.25)
    finally:
        port.write(b"0")
