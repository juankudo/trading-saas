"""Local Orchestrator for Google Colab GPU T4 — AsTrade Short: Market VS Trader.

Automates:
1. Bundle packaging (package_short_market_vs_trader_bundle.py)
2. Colab CLI session provisioning (colab new -s astrade-short-mvt --gpu T4)
3. Upload bundle and remote runner
4. Remote execution
5. Download of MP4 deliverables and audit frames
6. Clean session termination
"""

import os
from pathlib import Path
import subprocess
import sys
import time

REPO_ROOT = Path(__file__).resolve().parents[2]
import shutil as _shutil, sys as _sys
COLAB_EXE = Path(_shutil.which("colab") or (Path(_sys.executable).parent / "Scripts" / "colab.exe"))
SESSION_NAME = "astrade-short-mvt"
BUNDLE_ZIP = REPO_ROOT / "astrade_short_market_vs_trader_bundle.zip"
REMOTE_RUNNER = REPO_ROOT / "scripts/cloud/remote_runner_short_market_vs_trader.py"
OUTPUT_DIR = REPO_ROOT / "content/deliverables/videos"
AUDIT_FRAMES_DIR = OUTPUT_DIR / "audit_frames"

VIDEOS_TO_DOWNLOAD = [
    ("remote_es", "/content/trading-saas/content/deliverables/videos/AsTrade_Short_MarketVsTrader_ES.mp4", OUTPUT_DIR / "AsTrade_Short_MarketVsTrader_ES.mp4"),
    ("remote_en", "/content/trading-saas/content/deliverables/videos/AsTrade_Short_MarketVsTrader_EN.mp4", OUTPUT_DIR / "AsTrade_Short_MarketVsTrader_EN.mp4"),
]


def run_cmd(cmd: list[str], desc: str = "", check: bool = True) -> int:
    print(f"\n🚀 {desc}...")
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in p.stdout:
        print(line, end="", flush=True)
    p.wait()
    if check and p.returncode != 0:
        raise RuntimeError(f"Command failed with code {p.returncode}: {' '.join(cmd)}")
    return p.returncode


def main() -> None:
    t0 = time.time()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("🎬 ASTRADE CLOUD STUDIO — SHORT MARKET VS TRADER (COLAB T4 GPU)")
    print("=" * 70)

    # 1. Package bundle
    pack_script = REPO_ROOT / "scripts/cloud/package_short_market_vs_trader_bundle.py"
    run_cmd([sys.executable, str(pack_script)], "Packaging project bundle")

    if not COLAB_EXE.is_file():
        print(f"⚠️ colab.exe not found at {COLAB_EXE}. Bundle is ready at {BUNDLE_ZIP}")
        return

    # 2. Stop old session if any
    subprocess.run([str(COLAB_EXE), "stop", "-s", SESSION_NAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 3. Provision new session
    try:
        run_cmd([str(COLAB_EXE), "new", "-s", SESSION_NAME, "--gpu", "T4"], "Provisioning Colab VM with GPU T4")
    except Exception:
        print("⚠️ GPU T4 busy, falling back to High-RAM CPU...")
        run_cmd([str(COLAB_EXE), "new", "-s", SESSION_NAME], "Provisioning Colab VM with CPU")

    time.sleep(3)

    # 4. Upload files
    try:
        run_cmd([str(COLAB_EXE), "upload", "-s", SESSION_NAME, str(BUNDLE_ZIP), "/content/astrade_short_market_vs_trader_bundle.zip"], "Uploading bundle to Colab")
        run_cmd([str(COLAB_EXE), "upload", "-s", SESSION_NAME, str(REMOTE_RUNNER), "/content/remote_runner_short_market_vs_trader.py"], "Uploading remote runner")

        # 5. Execute remote runner
        run_cmd([str(COLAB_EXE), "exec", "-s", SESSION_NAME, "-f", str(REMOTE_RUNNER), "--timeout", "0"], "Executing remote render on Colab GPU T4")

        # 6. Download final MP4s
        for label, rem_path, loc_path in VIDEOS_TO_DOWNLOAD:
            run_cmd([str(COLAB_EXE), "download", "-s", SESSION_NAME, rem_path, str(loc_path)], f"Downloading {label}")

        # Download and extract audit frames zip
        rem_zip = "/content/trading-saas/content/deliverables/videos/audit_frames.zip"
        loc_zip = AUDIT_FRAMES_DIR / "audit_frames.zip"
        try:
            rc = run_cmd([str(COLAB_EXE), "download", "-s", SESSION_NAME, rem_zip, str(loc_zip)], "Downloading audit frames zip", check=False)
            if rc == 0 and loc_zip.is_file():
                import zipfile
                with zipfile.ZipFile(loc_zip, "r") as zf:
                    zf.extractall(AUDIT_FRAMES_DIR)
                loc_zip.unlink(missing_ok=True)
                print(f"  ✅ Extracted audit frames into {AUDIT_FRAMES_DIR}")
        except Exception as e:
            print(f"⚠️ Could not download audit frames zip: {e}")

    finally:
        # 7. Release VM
        print("\n🧹 Releasing Colab VM...")
        subprocess.run([str(COLAB_EXE), "stop", "-s", SESSION_NAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    elapsed = time.time() - t0
    print("\n" + "=" * 70)
    print(f"🏁 CLOUD RENDER FINISHED IN {elapsed:.1f}s")
    print("=" * 70)


if __name__ == "__main__":
    main()
