"""Remote Headless Runner for Google Colab GPU T4 — AsTrade Remotion Intro & Outro.

Executed on Colab VM:
1. Extracts bundle in /content/trading-saas.
2. Ensures Node.js >= 20 LTS, ffmpeg, and Chromium shared libraries (Ubuntu 22.04/24.04).
3. Installs Remotion dependencies (npm install) and Chromium browser (npx remotion browser ensure).
4. Verifies TypeScript compilation (npx tsc --noEmit).
5. Renders AsTradeIntro & AsTradeOutro (1080x1920, 30fps) to H.264 MP4s.
6. Renders key QA stills via npx remotion still and zips them for audit.
"""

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
BUNDLE_ZIP = Path("/content/astrade_remotion_intro_outro_bundle.zip")
OUT_VIDEOS_DIR = TARGET_DIR / "content/deliverables/videos"
AUDIT_FRAMES_DIR = OUT_VIDEOS_DIR / "audit_frames_remotion_ig"
AUDIT_ZIP_PATH = OUT_VIDEOS_DIR / "remotion_ig_audit_frames.zip"

NODE_VERSION = "v20.18.1"
NODE_TARBALL_URL = f"https://nodejs.org/dist/{NODE_VERSION}/node-{NODE_VERSION}-linux-x64.tar.xz"

COMPOSITIONS = [
    ("AsTradeIntro", OUT_VIDEOS_DIR / "AsTrade_IG_Intro_1080x1920.mp4", [0, 30, 60, 105], "intro"),
    ("AsTradeOutro", OUT_VIDEOS_DIR / "AsTrade_IG_Outro_1080x1920.mp4", [0, 45, 90, 150], "outro"),
]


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


def install_system_deps() -> None:
    print("\n[2/5] Installing system dependencies (ffmpeg, Chromium shared libs)...", flush=True)
    run_stream(["apt-get", "update", "-qq"])
    base_pkgs = [
        "ffmpeg",
        "xz-utils",
        "libnss3",
        "libnspr4",
        "libatk1.0-0",
        "libatk-bridge2.0-0",
        "libcups2",
        "libdrm2",
        "libxkbcommon0",
        "libxcomposite1",
        "libxdamage1",
        "libxfixes3",
        "libxrandr2",
        "libgbm1",
        "libpango-1.0-0",
        "libcairo2",
        "fonts-liberation",
        "fonts-dejavu-core",
    ]
    run_stream(["apt-get", "install", "-y", "-qq", *base_pkgs])

    # Handle Ubuntu 24.04 (libasound2t64) vs Ubuntu 22.04 (libasound2)
    rc_alsa = run_stream(["apt-get", "install", "-y", "-qq", "libasound2t64"], check=False)
    if rc_alsa != 0:
        run_stream(["apt-get", "install", "-y", "-qq", "libasound2"], check=False)

    ensure_node_20()


def render_with_gl_fallback(base_cmd: list[str], cwd: Path) -> None:
    rc = run_stream(base_cmd, cwd=cwd, check=False)
    if rc != 0:
        print("  ! Default GL renderer returned non-zero; retrying with --gl=swangle...", flush=True)
        run_stream([*base_cmd, "--gl=swangle"], cwd=cwd, check=True)


def main() -> None:
    print("=" * 70, flush=True)
    print("GOOGLE COLAB REMOTE RUNNER — ASTRADE REMOTION INTRO & OUTRO", flush=True)
    print("=" * 70, flush=True)

    # 1. Unzip bundle
    bundle_path = BUNDLE_ZIP
    if not bundle_path.is_file():
        fallback = Path("astrade_remotion_intro_outro_bundle.zip")
        if fallback.is_file():
            bundle_path = fallback
        else:
            raise FileNotFoundError(f"Bundle not found: {BUNDLE_ZIP}")

    print("[1/5] Extracting source bundle...", flush=True)
    if TARGET_DIR.exists():
        shutil.rmtree(TARGET_DIR, ignore_errors=True)
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(bundle_path, "r") as zf:
        zf.extractall(TARGET_DIR)
    print(f"  -> Extracted to {TARGET_DIR}", flush=True)

    # 2. System deps + Node 20
    install_system_deps()

    # 3. Install npm deps, verify tsc, ensure Remotion browser
    print("\n[3/5] Installing Remotion npm dependencies & verifying TypeScript...", flush=True)
    run_stream(["npm", "install", "--no-audit", "--no-fund"], cwd=REMOTION_DIR)
    run_stream(["npx", "tsc", "--noEmit"], cwd=REMOTION_DIR)
    run_stream(["npx", "remotion", "browser", "ensure"], cwd=REMOTION_DIR)

    # 4. Render Intro & Outro MP4s + QA stills
    print("\n[4/5] Rendering AsTradeIntro & AsTradeOutro (1080x1920 @ 30fps)...", flush=True)
    OUT_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    if AUDIT_FRAMES_DIR.exists():
        shutil.rmtree(AUDIT_FRAMES_DIR, ignore_errors=True)
    AUDIT_FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    for comp_id, out_mp4, still_frames, prefix in COMPOSITIONS:
        print(f"\n  --- Rendering {comp_id} -> {out_mp4.name} ---", flush=True)
        render_with_gl_fallback(
            [
                "npx",
                "remotion",
                "render",
                "src/index.ts",
                comp_id,
                str(out_mp4),
                "--codec=h264",
                "--pixel-format=yuv420p",
                "--crf=17",
            ],
            cwd=REMOTION_DIR,
        )

        for frame_idx in still_frames:
            still_path = AUDIT_FRAMES_DIR / f"{prefix}_f{frame_idx:03d}.png"
            render_with_gl_fallback(
                [
                    "npx",
                    "remotion",
                    "still",
                    "src/index.ts",
                    comp_id,
                    str(still_path),
                    f"--frame={frame_idx}",
                ],
                cwd=REMOTION_DIR,
            )

    # 5. Package audit stills & verify outputs
    print("\n[5/5] Verifying rendered MP4s & packaging QA stills...", flush=True)
    if AUDIT_ZIP_PATH.exists():
        AUDIT_ZIP_PATH.unlink()
    with zipfile.ZipFile(AUDIT_ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for png in sorted(AUDIT_FRAMES_DIR.glob("*.png")):
            zf.write(png, arcname=png.name)
            print(f"  + QA still: {png.name} ({png.stat().st_size / 1024:.1f} KB)", flush=True)

    for comp_id, out_mp4, _, _ in COMPOSITIONS:
        if not out_mp4.is_file() or out_mp4.stat().st_size < 100_000:
            raise RuntimeError(f"Rendered video missing or too small: {out_mp4}")
        mb = out_mp4.stat().st_size / (1024 * 1024)
        print(f"  OK {comp_id}: {out_mp4.name} ({mb:.2f} MB)", flush=True)
        if shutil.which("ffprobe"):
            run_stream(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v:0",
                    "-show_entries",
                    "stream=width,height,r_frame_rate,nb_frames,duration",
                    "-of",
                    "default=noprint_wrappers=1",
                    str(out_mp4),
                ],
                check=False,
            )

    print("\n" + "=" * 70, flush=True)
    print("REMOTE REMOTION RENDER COMPLETED SUCCESSFULLY!", flush=True)
    print("=" * 70, flush=True)


if __name__ == "__main__":
    main()
