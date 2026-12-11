"""Packager for Google Colab GPU T4 — AsTrade Short: Market VS Trader (9:16).

Creates 'astrade_short_market_vs_trader_bundle.zip' (< 10 MB).
"""

import os
from pathlib import Path
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[2]
ZIP_NAME = REPO_ROOT / "astrade_short_market_vs_trader_bundle.zip"

INCLUDE_FILES = [
    "content/templates/short_market_vs_trader.html",
    "scripts/render/render_short_market_vs_trader.py",
    "scripts/cloud/remote_runner_short_market_vs_trader.py",
    "scripts/audio/short_mvt_phonetics.py",
    "media/video1_assets/music/happy-beats-business-moves-vol-1-by-ende-dot-app.mp3",
]

INCLUDE_DIRS = [
    "scratch/short_market_vs_trader",
    "assets/logo",
]


def main() -> None:
    if ZIP_NAME.exists():
        try:
            ZIP_NAME.unlink()
        except Exception:
            pass

    file_count = 0
    total_bytes = 0

    print("=" * 70)
    print("📦 PACKAGING GOOGLE COLAB BUNDLE: SHORT MARKET VS TRADER")
    print("=" * 70)

    with zipfile.ZipFile(ZIP_NAME, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for rel_file in INCLUDE_FILES:
            full_path = REPO_ROOT / rel_file
            if full_path.is_file():
                zf.write(full_path, arcname=rel_file)
                file_count += 1
                total_bytes += full_path.stat().st_size
                print(f"  + [FILE] {rel_file}")
            else:
                print(f"  - [SKIP] {rel_file} (not found)")

        for rel_dir in INCLUDE_DIRS:
            full_dir = REPO_ROOT / rel_dir
            if not full_dir.exists():
                continue
            for root, _, files in os.walk(full_dir):
                for f in files:
                    if f.endswith((".pyc", ".tmp", ".webm", ".zip")) or "__pycache__" in root:
                        continue
                    full_f = Path(root) / f
                    arc = full_f.relative_to(REPO_ROOT).as_posix()
                    zf.write(full_f, arcname=arc)
                    file_count += 1
                    total_bytes += full_f.stat().st_size
                    print(f"  + [DIR]  {arc}")

    zip_mb = ZIP_NAME.stat().st_size / (1024 * 1024)
    print("\n" + "─" * 70)
    print(f"✅ Bundle created: {ZIP_NAME.name} ({zip_mb:.2f} MB)")
    print(f"📁 Files packaged: {file_count}")
    print("=" * 70)
    if zip_mb > 10.0:
        raise ValueError(f"Bundle size {zip_mb:.2f} MB exceeds 10 MB limit!")


if __name__ == "__main__":
    main()
