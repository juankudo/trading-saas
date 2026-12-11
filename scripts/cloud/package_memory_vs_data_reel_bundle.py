"""Packager for Google Colab GPU T4 — AsTrade Memory vs Data 3D Hybrid Reel."""

import os
from pathlib import Path
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[2]
ZIP_NAME = REPO_ROOT / "astrade_memory_vs_data_reel_bundle.zip"

INCLUDE_FILES = [
    "scripts/cloud/remote_runner_memory_vs_data_reel.py",
    "scripts/audio/astrade_phonetics.py",
    "scripts/audio/build_memory_vs_data_timeline.py",
    "content/productions/memory_vs_data_3d/generated/voiceover/rosesfield-voice_00001.mp3",
    "content/productions/memory_vs_data_3d/generated/music_ace_step15.mp3",
    "content/productions/memory_vs_data_3d/generated/s01_video/vd_cam_00001.mp4",
    "content/productions/memory_vs_data_3d/generated/s02_video/vd_cam_00002.mp4",
    "content/productions/memory_vs_data_3d/generated/s03_video/vd_cam_00003.mp4",
    "content/productions/memory_vs_data_3d/generated/s04_video/vd_cam_00004.mp4",
    "content/productions/memory_vs_data_3d/generated/s05_video/vd_cam_00005.mp4",
]

INCLUDE_DIRS = [
    "remotion",
]

EXCLUDE_DIR_NAMES = {"node_modules", "out", ".remotion", ".git", "__pycache__", "dist", "build"}
EXCLUDE_EXTENSIONS = (".pyc", ".tmp", ".webm", ".mp4", ".zip", ".log")


def main() -> None:
    if ZIP_NAME.exists():
        ZIP_NAME.unlink()
    file_count = 0
    print("=" * 70)
    print("PACKAGING GOOGLE COLAB BUNDLE: ASTRADE MEMORY VS DATA 3D REEL")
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
    if zip_mb > 25.0:
        raise ValueError(f"Bundle size {zip_mb:.2f} MB exceeds 25 MB limit!")


if __name__ == "__main__":
    main()
