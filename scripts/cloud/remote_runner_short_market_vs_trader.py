"""Remote Headless Runner for Google Colab GPU T4 — AsTrade Short: Market VS Trader.

Executed on Colab VM:
1. Extracts bundle in /content/trading-saas.
2. Installs dependencies: ffmpeg, xvfb, libgbm1, playwright chromium.
3. Executes render_short_market_vs_trader.py --lang all.
4. Confirms both 1080x1920 60 FPS MP4s exist in /content/trading-saas/content/deliverables/videos/.
"""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

TARGET_DIR = Path("/content/trading-saas")
BUNDLE_ZIP = Path("/content/astrade_short_market_vs_trader_bundle.zip")

FINAL_VIDEOS = [
    ("Spanish Short", TARGET_DIR / "content/deliverables/videos/AsTrade_Short_MarketVsTrader_ES.mp4"),
    ("English Short", TARGET_DIR / "content/deliverables/videos/AsTrade_Short_MarketVsTrader_EN.mp4"),
]


def main() -> None:
    print("=" * 70)
    print("🚀 GOOGLE COLAB REMOTE RUNNER — ASTRADE SHORT: MARKET VS TRADER")
    print("=" * 70)

    # 1. Unzip bundle
    if not BUNDLE_ZIP.is_file():
        # Check current working dir fallback
        fallback = Path("astrade_short_market_vs_trader_bundle.zip")
        if fallback.is_file():
            bundle_path = fallback
        else:
            raise FileNotFoundError(f"Bundle not found: {BUNDLE_ZIP}")
    else:
        bundle_path = BUNDLE_ZIP

    print("[1/4] 📦 Extracting project bundle...", flush=True)
    if TARGET_DIR.exists():
        shutil.rmtree(TARGET_DIR, ignore_errors=True)
    TARGET_DIR.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(bundle_path, "r") as zf:
        zf.extractall(TARGET_DIR)
    print(f"  -> Extracted to: {TARGET_DIR}", flush=True)

    # 2. Install dependencies
    print("\n[2/4] ⚙️ Installing system & python packages (Playwright, FFmpeg)...", flush=True)
    subprocess.run(["apt-get", "update", "-qq"])
    subprocess.run(["apt-get", "install", "-y", "-qq", "ffmpeg", "xvfb", "libasound2", "libgbm1"])
    print("  -> System packages installed. Installing python packages...", flush=True)
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-q", "playwright", "imageio-ffmpeg"],
        check=True,
    )
    print("  -> Installing Playwright Chromium browser & deps...", flush=True)
    subprocess.run(["playwright", "install", "chromium"])
    subprocess.run(["playwright", "install-deps", "chromium"])
    print("  -> Environment ready.", flush=True)

    # 3. Render videos
    print("\n[3/4] 🎬 Rendering Shorts with Playwright & FFmpeg...")
    render_script = TARGET_DIR / "scripts/render/render_short_market_vs_trader.py"
    if shutil.which("xvfb-run"):
        cmd = ["xvfb-run", "-a", sys.executable, str(render_script), "--lang", "all"]
    else:
        cmd = [sys.executable, str(render_script), "--lang", "all"]

    proc = subprocess.Popen(
        cmd,
        cwd=str(TARGET_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    for line in proc.stdout:
        print(line, end="", flush=True)
    proc.wait()

    if proc.returncode != 0:
        raise RuntimeError(f"Rendering failed with code {proc.returncode}")

    # 4. Verify deliverables
    print("\n[4/4] 🔍 Verifying deliverables...", flush=True)
    all_ok = True
    for label, vpath in FINAL_VIDEOS:
        if vpath.is_file() and vpath.stat().st_size > 500_000:
            mb = vpath.stat().st_size / (1024 * 1024)
            print(f"  ✅ {label}: {vpath.name} ({mb:.2f} MB)", flush=True)
        else:
            print(f"  ❌ {label} missing or corrupted: {vpath}", flush=True)
            all_ok = False

    audit_frames_dir = TARGET_DIR / "content/deliverables/videos/audit_frames"
    if audit_frames_dir.exists():
        shutil.make_archive(str(audit_frames_dir), "zip", str(audit_frames_dir))
        print(f"  ✅ Zipped audit frames to {audit_frames_dir}.zip", flush=True)

    if not all_ok:
        raise RuntimeError("Deliverable validation failed!")

    print("\n" + "=" * 70)
    print("🏆 REMOTE RUNNER COMPLETED WITH 100% SUCCESS!")
    print("=" * 70)


if __name__ == "__main__":
    main()
