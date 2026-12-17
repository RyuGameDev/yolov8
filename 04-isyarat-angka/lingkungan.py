"""Pengaturan lokal. Jalankan tanpa mengirim data ke layanan training."""
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
os.environ.setdefault("YOLO_OFFLINE", "true")
os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT / ".yolo"))
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("OMP_WAIT_POLICY", "PASSIVE")
os.environ.setdefault("KMP_BLOCKTIME", "0")

# Python bawaan Codex di Windows membawa runtime Visual C++ di direktori ini.
# Instalasi Python biasa memakai runtime sistem.
if os.name == "nt":
    runtime = Path(sys.base_prefix).parent / "native" / "poppler" / "Library" / "bin"
    if (runtime / "msvcp140.dll").is_file():
        _dll = os.add_dll_directory(str(runtime))
