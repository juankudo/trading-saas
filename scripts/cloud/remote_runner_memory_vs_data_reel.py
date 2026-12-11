"""Remote Headless Runner for Google Colab GPU T4 — AsTrade Memory vs Data 3D Hybrid Reel."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Optional
import urllib.request
import zipfile

TARGET_DIR = Path("/content/trading-saas")
REMOTION_DIR = TARGET_DIR / "remotion"
BUNDLE_ZIP = Path("/content/astrade_memory_vs_data_reel_bundle.zip")
OUT_VIDEOS_DIR = TARGET_DIR / "content/deliverables/videos"
FINAL_MP4 = OUT_VIDEOS_DIR / "AsTrade_IG_MemoryVsData_3D_1080x1920.mp4"
AUDIT_FRAMES_DIR = OUT_VIDEOS_DIR / "audit_frames_memory_vs_data_reel"
AUDIT_ZIP_PATH = OUT_VIDEOS_DIR / "memory_vs_data_audit_frames.zip"

NODE_VERSION = "v20.18.1"
NODE_TARBALL_URL = f"https://nodejs.org/dist/{NODE_VERSION}/node-{NODE_VERSION}-linux-x64.tar.xz"


def run_stream(cmd: list[str], cwd: Optional[Path] = None, check: bool = True) -> int:
    print(f"  $ {' '.join(cmd)}", flush=True)
    proc = subprocess.Popen(
        cmd, cwd=str(cwd) if cwd else None, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        print(line, end="", flush=True)
    proc.wait()
    if check and proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}")
    return proc.returncode


def ensure_node_20() -> None:
    node_bin = shutil.which("node")
    if node_bin:
        out = subprocess.check_output([node_bin, "-v"], text=True).strip()
        try:
            if int(out.lstrip("v").split(".")[0]) >= 20:
                return
        except Exception:
            pass
    tar_path = Path("/tmp/node20.tar.xz")
    urllib.request.urlretrieve(NODE_TARBALL_URL, tar_path)
    run_stream(["tar", "-xJf", str(tar_path), "-C", "/usr/local", "--strip-components=1"])
    tar_path.unlink(missing_ok=True)
    os.environ["PATH"] = f"/usr/local/bin:{os.environ.get('PATH', '')}"


def main() -> None:
    print("=" * 70)
    print("GOOGLE COLAB REMOTE RUNNER — ASTRADE MEMORY VS DATA 3D REEL")
    print("=" * 70)

    bundle_path = BUNDLE_ZIP if BUNDLE_ZIP.is_file() else Path("astrade_memory_vs_data_reel_bundle.zip")
    if not bundle_path.is_file():
        raise FileNotFoundError(f"Bundle not found: {BUNDLE_ZIP}")

    if TARGET_DIR.exists():
        shutil.rmtree(TARGET_DIR, ignore_errors=True)
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(bundle_path, "r") as zf:
        zf.extractall(TARGET_DIR)

    run_stream(["apt-get", "update", "-qq"])
    pkgs = [
        "ffmpeg", "xvfb", "xz-utils", "libnss3", "libnspr4", "libatk1.0-0",
        "libatk-bridge2.0-0", "libcups2", "libdrm2", "libxkbcommon0",
        "libxcomposite1", "libxdamage1", "libxfixes3", "libxrandr2", "libgbm1",
        "libpango-1.0-0", "libcairo2",
    ]
    run_stream(["apt-get", "install", "-y", "-qq"] + pkgs)
    run_stream(["apt-get", "install", "-y", "-qq", "libasound2t64"], check=False)
    ensure_node_20()
    run_stream([sys.executable, "-m", "pip", "install", "-q", "faster-whisper"], check=False)

    run_stream([sys.executable, "scripts/audio/build_memory_vs_data_timeline.py"], cwd=TARGET_DIR)

    run_stream(["npm", "install", "--no-audit", "--no-fund"], cwd=REMOTION_DIR)
    run_stream(["npx", "remotion", "browser", "ensure"], cwd=REMOTION_DIR)
    run_stream(["npx", "tsc", "--noEmit"], cwd=REMOTION_DIR)

    OUT_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    run_stream(
        [
            "npx",
            "remotion",
            "render",
            "AsTradeMemoryVsDataReel",
            str(FINAL_MP4),
            "--codec=h264",
            "--pixel-format=yuv420p",
            "--concurrency=2",
        ],
        cwd=REMOTION_DIR,
    )

    if not FINAL_MP4.is_file() or FINAL_MP4.stat().st_size < 450_000:
        raise RuntimeError(f"Final MP4 missing or too small: {FINAL_MP4}")

    probe_out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-print_format", "json", str(FINAL_MP4)],
        text=True,
    )
    info = json.loads(probe_out)
    dur = float(info["format"]["duration"])
    print(f"PROBED FINAL VIDEO: {dur:.2f}s, {info['format']['size']} bytes")

    audit_secs = [1, 2, 4, 6, 8, 10, 12, 14, 16, 17]
    for sec in audit_secs:
        t = min(float(sec), max(0.5, dur - 0.25))
        png_path = AUDIT_FRAMES_DIR / f"mvd_sec_{sec:02d}.png"
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(FINAL_MP4), "-frames:v", "1", str(png_path)],
            check=True,
        )

    with zipfile.ZipFile(AUDIT_ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(AUDIT_FRAMES_DIR.glob("*.png")):
            zf.write(p, arcname=p.name)

    print("REMOTE RUNNER COMPLETED WITH 100% SUCCESS!")


if __name__ == "__main__":
    main()
