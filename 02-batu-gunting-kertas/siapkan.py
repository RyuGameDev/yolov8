"""Opsional, unduh salinan dataset yang sama jika folder dataset belum ada."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = "Xuban/rock-paper-scissors-roboflow"
COMMIT = "425d28ee29ed2f13b0427b12bd70f49debb7fc45"


def main():
    target = ROOT / "dataset"
    if (target / "data.yaml").exists() and len(list(target.glob("images/*/*.jpg"))) == 1585:
        print("Dataset sudah ada. Gunakan cek.py untuk memeriksa.")
        return
    try:
        from huggingface_hub import snapshot_download
    except ImportError:
        raise SystemExit("Pasang huggingface_hub hanya jika perlu mengunduh ulang.")
    snapshot_download(REPO, repo_type="dataset", revision=COMMIT, token=False,
                      allow_patterns=["images/*/*.jpg", "labels/*/*.txt", "data.yaml", "README.md"],
                      local_dir=target, max_workers=4)


if __name__ == "__main__":
    main()
