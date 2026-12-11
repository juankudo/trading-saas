"""Packager for Google Colab GPU T4 — AsTrade Calculator 2.5D Instagram Reel.

Packages source-only files (excluding node_modules, out, .remotion, caches)
into 'astrade_calc_reel_bundle.zip' (< 10 MB).
"""

import os
from pathlib import Path
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[2]
ZIP_NAME = REPO_ROOT / "astrade_calc_reel_bundle.zip"

INCLUDE_FILES = [
    "scripts/cloud/remote_runner_calc_reel.py",
    "scripts/audio/generate_calc_reel_audio.py",
    "scripts/render/capture_calc_reel_screenshots.py",
    "js/auth.js",
    "js/i18n.js",
    "media/video1_assets/music/happy-beats-business-moves-vol-1-by-ende-dot-app.mp3",
]

INCLUDE_DIRS = [
    "remotion",
    "calculadora",
    "assets/logo",
    "scratch/short_market_vs_trader/sfx",
    "media/video1_assets/sfx",
]

EXCLUDE_DIR_NAMES = {
    "node_modules",
    "out",
    ".remotion",
    ".git",
    "__pycache__",
    "dist",
    "build",
}

EXCLUDE_EXTENSIONS = (
    ".pyc",
    ".tmp",
    ".webm",
    ".mp4",
    ".zip",
    ".log",
)


def main() -> None:
    if ZIP_NAME.exists():
        ZIP_NAME.unlink()

    file_count = 0
    total_bytes = 0

    print("=" * 70)
    print("PACKAGING GOOGLE COLAB BUNDLE: ASTRADE CALC REEL (2.5D)")
    print("=" * 70)

    with zipfile.ZipFile(
        ZIP_NAME, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
    ) as zf:
        for rel_file in INCLUDE_FILES:
            full_path = REPO_ROOT / rel_file
            if not full_path.is_file():
                raise FileNotFoundError(f"Required file missing: {full_path}")
            zf.write(full_path, arcname=rel_file)
            file_count += 1
            total_bytes += full_path.stat().st_size
            print(f"  + [FILE] {rel_file}")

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
                    arc = full_f.relative_to(REPO_ROOT).as_posix()
                    zf.write(full_f, arcname=arc)
                    file_count += 1
                    total_bytes += full_f.stat().st_size
                    print(f"  + [DIR]  {arc}")

    zip_mb = ZIP_NAME.stat().st_size / (1024 * 1024)
    raw_mb = total_bytes / (1024 * 1024)
    print("\n" + "-" * 70)
    print(f"Bundle created: {ZIP_NAME.name} ({zip_mb:.3f} MB compressed / {raw_mb:.3f} MB raw)")
    print(f"Files packaged: {file_count}")
    print("=" * 70)

    if zip_mb > 10.0:
        raise ValueError(f"Bundle size {zip_mb:.2f} MB exceeds 10 MB limit!")


if __name__ == "__main__":
    main()
