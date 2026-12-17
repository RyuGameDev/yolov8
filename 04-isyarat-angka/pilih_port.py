"""Hanya buka perangkat yang dipilih dari daftar port serial komputer."""
from pathlib import Path
import sys
if sys.flags.isolated:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from serial.tools import list_ports
from demo import main


def pilih():
    ports = {p.device.upper(): p for p in list_ports.comports()}
    print("Angkat roda pada dudukan. Periksa Robot.ino dan tutup Serial Monitor.")
    for nama, info in ports.items():
        print(nama, info.description)
    port = input("Ketik port COM robot, atau Enter untuk batal > ").strip().upper()
    if port not in ports:
        print("Dibatalkan. Tidak ada port dibuka.")
        return
    sys.argv = ["demo.py", "--port", ports[port].device]
    main()


if __name__ == "__main__":
    pilih()
