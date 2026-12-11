"""Packager for Google Colab GPU T4 — AsTrade Stagnant Evaluations 2.5D Reel."""

import os
from pathlib import Path
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[2]
ZIP_NAME = REPO_ROOT / "astrade_stagnant_reel_bundle.zip"

INCLUDE_FILES = [
    "scripts/cloud/remote_runner_stagnant_reel.py",
    "scripts/audio/generate_stagnant_reel_audio.py",
    "scripts/render/capture_stagnant_reel_screenshots.py",
    "app.html",
    "media/video1_assets/music/happy-beats-business-moves-vol-1-by-ende-dot-app.mp3",
]

INCLUDE_DIRS = [
    "remotion",
    "js",
    "css",
    "assets/logo",
    "scratch/short_market_vs_trader/sfx",
    "scratch/short_market_vs_trader/ui_assets",
    "media/video1_assets/sfx",
]

EXCLUDE_DIR_NAMES = {"node_modules", "out", ".remotion", ".git", "__pycache__", "dist", "build"}
EXCLUDE_EXTENSIONS = (".pyc", ".tmp", ".webm", ".mp4", ".zip", ".log")


def main() -> None:
    if ZIP_NAME.exists():
        ZIP_NAME.unlink()
    file_count = 0
    print("=" * 70)
    print("PACKAGING GOOGLE COLAB BUNDLE: ASTRADE STAGNANT REEL (2.5D)")
    print("=" * 70)
    with zipfile.ZipFile(ZIP_NAME, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for rel_file in INCLUDE_FILES:
            full_path = REPO_ROOT / rel_file
            if not full_path.is_file():
                raise FileNotFoundError(f"Required file missing: {full_path}")
            zf.write(full_path, arcname=rel_file)
            file_count += 1
        for rel_dir in INCLUDE_DIRS:
            full_dir = REPO_ROOT / rel_dir
            if not full_dir.exists():
                raise FileNotFoundError(f"Required directory missing: {full_dir}")
            for root, dirs, files in os.walk(full_dir):
                dirs[:] = [d for d in sorted(dirs) if d not in EXCLUDE_DIR_NAMES]
                for fname in sorted(files):
                    if fname.endswith(EXCLUDE_EXTENSIONS):
                        continue
                    full_f = Path(root) / fname
                    zf.write(full_f, arcname=full_f.relative_to(REPO_ROOT).as_posix())
                    file_count += 1
    zip_mb = ZIP_NAME.stat().st_size / (1024 * 1024)
    print(f"Bundle created: {ZIP_NAME.name} ({zip_mb:.3f} MB compressed, {file_count} files)")
    if zip_mb > 10.0:
        raise ValueError(f"Bundle size {zip_mb:.2f} MB exceeds 10 MB limit!")


if __name__ == "__main__":
    main()
