"""Remote Headless Runner for Google Colab GPU T4 — AsTrade New Year Reel (2.5D)."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import Optional
import urllib.request
import zipfile

TARGET_DIR = Path("/content/trading-saas")
REMOTION_DIR = TARGET_DIR / "remotion"
BUNDLE_ZIP = Path("/content/astrade_new_year_reel_bundle.zip")
TIMELINE_JSON = REMOTION_DIR / "src/data/newYearReelTimeline.json"
OUT_VIDEOS_DIR = TARGET_DIR / "content/deliverables/videos"
FINAL_MP4 = OUT_VIDEOS_DIR / "AsTrade_IG_NewYearReel_1080x1920.mp4"
AUDIT_FRAMES_DIR = OUT_VIDEOS_DIR / "audit_frames_new_year_reel"
AUDIT_ZIP_PATH = OUT_VIDEOS_DIR / "new_year_reel_audit_frames.zip"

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


def verify_gpu_t4() -> None:
    print("  Checking GPU availability via nvidia-smi...", flush=True)
    res = subprocess.run(
        ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0 or not res.stdout.strip():
        raise RuntimeError(f"GPU verification failed (nvidia-smi rc={res.returncode}): {res.stderr.strip()}")
    gpu_info = res.stdout.strip()
    print(f"  -> GPU verified: {gpu_info}", flush=True)
    run_stream(["nvidia-smi"], check=True)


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


def validate_mp4_ffprobe(mp4_path: Path) -> float:
    probe_out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-print_format", "json", str(mp4_path)],
        text=True,
    )
    info = json.loads(probe_out)
    streams = info.get("streams", [])
    video_streams = [s for s in streams if s.get("codec_type") == "video"]
    audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
    if not video_streams:
        raise RuntimeError("ffprobe: no video stream found")
    if not audio_streams:
        raise RuntimeError("ffprobe: no audio stream found")

    v = video_streams[0]
    a = audio_streams[0]
    dur = float(info["format"]["duration"])

    if v.get("width") != 1080 or v.get("height") != 1920:
        raise RuntimeError(f"ffprobe: invalid dimensions {v.get('width')}x{v.get('height')}, expected 1080x1920")
    if v.get("codec_name") != "h264":
        raise RuntimeError(f"ffprobe: invalid video codec {v.get('codec_name')}, expected h264")
    if v.get("pix_fmt") != "yuv420p":
        raise RuntimeError(f"ffprobe: invalid pix_fmt {v.get('pix_fmt')}, expected yuv420p")
    if v.get("r_frame_rate") != "30/1":
        raise RuntimeError(f"ffprobe: invalid r_frame_rate {v.get('r_frame_rate')}, expected 30/1")

    if a.get("codec_name") != "aac":
        raise RuntimeError(f"ffprobe: invalid audio codec {a.get('codec_name')}, expected aac")
    if int(a.get("sample_rate", 0)) != 48000:
        raise RuntimeError(f"ffprobe: invalid audio sample_rate {a.get('sample_rate')}, expected 48000")

    if not (45.0 <= dur <= 60.0):
        raise RuntimeError(f"ffprobe: duration {dur:.3f}s outside [45.0, 60.0]")

    print(
        f"  -> ffprobe OK: {mp4_path.name} ({mp4_path.stat().st_size / (1024 * 1024):.2f} MB, "
        f"{dur:.3f}s, {v.get('width')}x{v.get('height')}, {v.get('codec_name')}/{v.get('pix_fmt')}, "
        f"{v.get('r_frame_rate')}, audio={a.get('codec_name')}@{a.get('sample_rate')}Hz)",
        flush=True,
    )
    return dur


def validate_loudness_ebur128(mp4_path: Path) -> float:
    res = subprocess.run(
        ["ffmpeg", "-i", str(mp4_path), "-af", "ebur128=framelog=verbose", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg ebur128 failed ({res.returncode}): {res.stderr[-800:]}")
    match = re.search(r"Summary:[\s\S]*?Integrated loudness:\s*I:\s*([-\d.]+)\s*LUFS", res.stderr)
    if not match:
        raise RuntimeError("ebur128 Summary Integrated loudness block not found in ffmpeg stderr")
    integrated_lufs = float(match.group(1))
    print(f"  -> ebur128 Summary Integrated Loudness: {integrated_lufs:.2f} LUFS", flush=True)
    if not (-16.5 <= integrated_lufs <= -13.5):
        raise RuntimeError(f"Integrated loudness {integrated_lufs:.2f} LUFS outside [-16.5, -13.5]")
    return integrated_lufs


def main() -> None:
    print("=" * 70)
    print("GOOGLE COLAB REMOTE RUNNER — ASTRADE NEW YEAR REEL (2.5D)")
    print("=" * 70)

    verify_gpu_t4()

    bundle_path = BUNDLE_ZIP if BUNDLE_ZIP.is_file() else Path("astrade_new_year_reel_bundle.zip")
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
    run_stream([sys.executable, "-m", "pip", "install", "-q", "edge-tts", "playwright"])
    run_stream(["playwright", "install", "chromium"])
    run_stream(["playwright", "install-deps", "chromium"], check=False)

    cap_cmd = [sys.executable, "scripts/render/capture_new_year_reel_screenshots.py"]
    if shutil.which("xvfb-run"):
        cap_cmd = ["xvfb-run", "-a"] + cap_cmd
    run_stream(cap_cmd, cwd=TARGET_DIR)
    run_stream([sys.executable, "scripts/audio/generate_new_year_reel_audio.py"], cwd=TARGET_DIR)

    timeline = json.loads(TIMELINE_JSON.read_text(encoding="utf-8"))
    print(
        f"  -> Timeline metrics: totalFrames={timeline['totalFrames']}, "
        f"durationSeconds={timeline['durationSeconds']}, "
        f"acts={json.dumps(timeline['acts'])}, "
        f"lastSubtitleEndFrame={timeline['subtitles'][-1]['endFrame']}",
        flush=True,
    )

    run_stream(["npm", "install", "--no-audit", "--no-fund"], cwd=REMOTION_DIR)
    run_stream(["npx", "remotion", "browser", "ensure"], cwd=REMOTION_DIR)
    run_stream(["npx", "tsc", "--noEmit"], cwd=REMOTION_DIR)

    OUT_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    run_stream(
        [
            "npx", "remotion", "render", "AsTradeNewYearReel", str(FINAL_MP4),
            "--codec=h264", "--pixel-format=yuv420p", "--concurrency=2",
        ],
        cwd=REMOTION_DIR,
    )

    if not FINAL_MP4.is_file() or FINAL_MP4.stat().st_size < 500_000:
        raise RuntimeError(f"Final MP4 missing or too small: {FINAL_MP4}")

    dur = validate_mp4_ffprobe(FINAL_MP4)
    validate_loudness_ebur128(FINAL_MP4)

    fps = float(timeline.get("fps", 30))
    acts = timeline["acts"]
    prob = acts["problem"]
    disc = acts["discipline"]
    show = acts["showcase"]
    total_frames = int(timeline["totalFrames"])
    outro_frames = int(timeline["outroFrames"])

    act_stills: list[tuple[str, float]] = [
        ("new_year_act1_start.png", prob["startFrame"] / fps + 0.6),
        ("new_year_act1_error.png", (prob["startFrame"] + prob["errorLocalFrame"]) / fps + 0.6),
        ("new_year_act2_start.png", disc["startFrame"] / fps + 0.6),
        ("new_year_act2_unlock.png", (disc["startFrame"] + disc["unlockLocalFrame"]) / fps + 0.6),
        ("new_year_act3_beat1.png", (show["startFrame"] + int(show["durationFrames"] * 0.17)) / fps),
        ("new_year_act3_beat2.png", (show["startFrame"] + int(show["durationFrames"] * 0.51)) / fps),
        ("new_year_act3_beat3.png", (show["startFrame"] + int(show["durationFrames"] * 0.84)) / fps),
        ("new_year_outro.png", (total_frames - outro_frames) / fps + 1.5),
    ]
    for sec in [2, 10, 18, 26, 34, 41, 46]:
        if sec < dur:
            act_stills.append((f"new_year_sec_{sec:02d}.png", float(sec)))

    for fname, ts in act_stills:
        if 0 <= ts < dur:
            out_png = AUDIT_FRAMES_DIR / fname
            run_stream(
                ["ffmpeg", "-y", "-ss", f"{ts:.3f}", "-i", str(FINAL_MP4), "-vframes", "1", "-q:v", "2", str(out_png)],
                check=False,
            )

    png_files = sorted(AUDIT_FRAMES_DIR.glob("*.png"))
    if not png_files:
        raise RuntimeError(f"Zero QA PNG frames extracted in {AUDIT_FRAMES_DIR}")
    print(f"  -> Extracted {len(png_files)} QA PNG frames.", flush=True)

    shutil.make_archive(str(AUDIT_ZIP_PATH.with_suffix("")), "zip", str(AUDIT_FRAMES_DIR))
    print("REMOTE RUNNER COMPLETED WITH 100% SUCCESS!")


if __name__ == "__main__":
    main()
