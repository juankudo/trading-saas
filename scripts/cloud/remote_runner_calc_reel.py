"""Remote Headless Runner for Google Colab GPU T4 — AsTrade Calc Reel (2.5D).

Executed on Colab VM:
1. Extracts bundle in /content/trading-saas.
2. Ensures Node.js >= 20 LTS, ffmpeg, xvfb, Python edge-tts & playwright.
3. Captures fresh @2x screenshots of calculadora/index.html.
4. Generates Spanish TTS (es-MX-JorgeNeural) + ducked BGM + SFX + timeline JSON.
5. Installs Remotion deps, runs tsc --noEmit, renders AsTradeCalcReel MP4.
6. Verifies MP4 with ffprobe and extracts QA stills.
"""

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
BUNDLE_ZIP = Path("/content/astrade_calc_reel_bundle.zip")
OUT_VIDEOS_DIR = TARGET_DIR / "content/deliverables/videos"
FINAL_MP4 = OUT_VIDEOS_DIR / "AsTrade_IG_CalcReel_1080x1920.mp4"
AUDIT_FRAMES_DIR = OUT_VIDEOS_DIR / "audit_frames_calc_reel"
AUDIT_ZIP_PATH = OUT_VIDEOS_DIR / "calc_reel_audit_frames.zip"

NODE_VERSION = "v20.18.1"
NODE_TARBALL_URL = f"https://nodejs.org/dist/{NODE_VERSION}/node-{NODE_VERSION}-linux-x64.tar.xz"


def run_stream(cmd: list[str], cwd: Optional[Path] = None, check: bool = True) -> int:
    print(f"  $ {' '.join(cmd)}", flush=True)
    proc = subprocess.Popen(
        cmd,
        cwd=str(cwd) if cwd else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        print(line, end="", flush=True)
    proc.wait()
    if check and proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}")
    return proc.returncode


def ensure_node_20() -> None:
    need_install = True
    node_bin = shutil.which("node")
    if node_bin:
        out = subprocess.check_output([node_bin, "-v"], text=True).strip()
        print(f"  -> Found existing Node.js: {out}", flush=True)
        try:
            major = int(out.lstrip("v").split(".")[0])
            if major >= 20:
                need_install = False
        except Exception:
            need_install = True

    if not need_install:
        return

    print(f"  -> Installing Node.js {NODE_VERSION} LTS into /usr/local...", flush=True)
    tar_path = Path("/tmp/node20.tar.xz")
    urllib.request.urlretrieve(NODE_TARBALL_URL, tar_path)
    run_stream(["tar", "-xJf", str(tar_path), "-C", "/usr/local", "--strip-components=1"])
    tar_path.unlink(missing_ok=True)
    os.environ["PATH"] = f"/usr/local/bin:{os.environ.get('PATH', '')}"
    run_stream(["node", "-v"])
    run_stream(["npm", "-v"])


def main() -> None:
    print("=" * 70)
    print("GOOGLE COLAB REMOTE RUNNER — ASTRADE CALC REEL (2.5D)")
    print("=" * 70)

    bundle_path = BUNDLE_ZIP if BUNDLE_ZIP.is_file() else Path("astrade_calc_reel_bundle.zip")
    if not bundle_path.is_file():
        raise FileNotFoundError(f"Bundle not found: {BUNDLE_ZIP}")

    print("[1/6] Extracting project bundle...", flush=True)
    if TARGET_DIR.exists():
        shutil.rmtree(TARGET_DIR, ignore_errors=True)
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(bundle_path, "r") as zf:
        zf.extractall(TARGET_DIR)
    print(f"  -> Extracted to: {TARGET_DIR}", flush=True)

    print("\n[2/6] Installing system & Python deps (ffmpeg, Chromium, edge-tts, playwright)...", flush=True)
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
    run_stream([sys.executable, "-m", "pip", "install", "-q", "edge-tts", "playwright"])
    run_stream(["playwright", "install", "chromium"])
    run_stream(["playwright", "install-deps", "chromium"], check=False)

    print("\n[3/6] Capturing fresh @2x calculator screenshots & generating TTS/BGM/SFX...", flush=True)
    cap_cmd = [sys.executable, "scripts/render/capture_calc_reel_screenshots.py"]
    if shutil.which("xvfb-run"):
        cap_cmd = ["xvfb-run", "-a"] + cap_cmd
    run_stream(cap_cmd, cwd=TARGET_DIR)
    run_stream([sys.executable, "scripts/audio/generate_calc_reel_audio.py"], cwd=TARGET_DIR)

    print("\n[4/6] Installing Remotion npm packages & typechecking...", flush=True)
    run_stream(["npm", "install", "--no-audit", "--no-fund"], cwd=REMOTION_DIR)
    run_stream(["npx", "remotion", "browser", "ensure"], cwd=REMOTION_DIR)
    run_stream(["npx", "tsc", "--noEmit"], cwd=REMOTION_DIR)

    print("\n[5/6] Rendering AsTradeCalcReel (1080x1920, 30fps)...", flush=True)
    OUT_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    run_stream(
        [
            "npx", "remotion", "render", "AsTradeCalcReel",
            str(FINAL_MP4), "--codec=h264", "--pixel-format=yuv420p", "--concurrency=2",
        ],
        cwd=REMOTION_DIR,
    )

    print("\n[6/6] Verifying MP4 with ffprobe & extracting QA stills...", flush=True)
    if not FINAL_MP4.is_file() or FINAL_MP4.stat().st_size < 1_000_000:
        raise RuntimeError(f"Final MP4 missing or too small: {FINAL_MP4}")

    probe_out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_streams", "-show_format",
            "-print_format", "json", str(FINAL_MP4),
        ],
        text=True,
    )
    info = json.loads(probe_out)
    dur = float(info["format"]["duration"])
    print(f"  -> Probed MP4: {FINAL_MP4.name} ({FINAL_MP4.stat().st_size / (1024*1024):.2f} MB, {dur:.2f}s)")

    for sec in [2, 8, 20, 32, 44, 52]:
        if sec < dur:
            out_png = AUDIT_FRAMES_DIR / f"calc_reel_sec_{sec:02d}.png"
            run_stream(
                ["ffmpeg", "-y", "-ss", str(sec), "-i", str(FINAL_MP4), "-vframes", "1", "-q:v", "2", str(out_png)],
                check=False,
            )

    shutil.make_archive(str(AUDIT_ZIP_PATH.with_suffix("")), "zip", str(AUDIT_FRAMES_DIR))
    print("\n" + "=" * 70)
    print("REMOTE RUNNER COMPLETED WITH 100% SUCCESS!")
    print("=" * 70)


if __name__ == "__main__":
    main()
