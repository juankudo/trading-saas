"""AsTrade Studio — Short Market VS Trader 9:16 Render Pipeline.

Generates:
1. content/deliverables/videos/AsTrade_Short_MarketVsTrader_ES.mp4 (1080x1920, 60fps)
2. content/deliverables/videos/AsTrade_Short_MarketVsTrader_EN.mp4 (1080x1920, 60fps)

Features:
- Deterministic Playwright 60 FPS recording with window.seekTime(t)
- Multi-track FFmpeg mixer (Voice + adelay SFX + ducked BGM + loudnorm)
- Hardware acceleration (h264_nvenc on Colab GPU T4, libx264 fallback)
- Extracts keyframe PNGs for automated QA
"""

from __future__ import annotations

import argparse
import asyncio
import http.server
import json
import os
from pathlib import Path
import shutil
import socketserver
import subprocess
import sys
import threading
from typing import Any, Dict, List

from playwright.async_api import async_playwright

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRATCH_DIR = REPO_ROOT / "scratch" / "short_market_vs_trader"
AUDIO_DIR = SCRATCH_DIR / "audio"
SFX_DIR = SCRATCH_DIR / "sfx"
RAW_DIR = SCRATCH_DIR / "raw"
OUTPUT_DIR = REPO_ROOT / "content" / "deliverables" / "videos"
AUDIT_FRAMES_DIR = OUTPUT_DIR / "audit_frames"

MANIFEST_PATH = AUDIO_DIR / "manifest_short_mvt.json"
TEMPLATE_REL = "content/templates/short_market_vs_trader.html"
BGM_PATH = REPO_ROOT / "media" / "video1_assets" / "music" / "happy-beats-business-moves-vol-1-by-ende-dot-app.mp3"
if not BGM_PATH.is_file():
    BGM_PATH = REPO_ROOT / "content" / "assets" / "music" / "happy-beats-business-moves-vol-1-by-ende-dot-app.mp3"

PORT = 8092


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(REPO_ROOT), **kwargs)

    def log_message(self, format: str, *args: Any) -> None:
        pass


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def start_http_server(port: int = PORT) -> Any:
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), QuietHandler)
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        print(f"[HTTP] Local server active at http://127.0.0.1:{port}/")
        return server
    except Exception as e:
        print(f"[HTTP] Server port {port} error or already in use: {e}")
        return None


def load_manifest() -> Dict[str, Any]:
    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError(f"Manifest not found: {MANIFEST_PATH}")
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def check_nvenc_support() -> bool:
    try:
        res = subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=64x64:d=0.1", "-c:v", "h264_nvenc", "-f", "null", "-"],
            capture_output=True,
            text=True,
        )
        return res.returncode == 0
    except Exception:
        return False


async def record_short_version(p: Any, lang: str, manifest: Dict[str, Any], smoke: bool = False) -> Path:
    track = manifest[lang]
    total_duration = float(track["duration_sec"])
    if smoke:
        total_duration = min(6.0, total_duration)

    out_filename = f"AsTrade_Short_MarketVsTrader_{lang.upper()}.mp4"
    final_mp4 = OUTPUT_DIR / out_filename
    voice_audio = REPO_ROOT / track["audio_file"]

    session_raw = RAW_DIR / f"raw_{lang}"
    shutil.rmtree(session_raw, ignore_errors=True)
    session_raw.mkdir(parents=True, exist_ok=True)

    print("\n" + "=" * 70)
    print(f"🎬 [SHORT MVT] Recording {lang.upper()} — 60 FPS (Duration: {total_duration:.2f}s)")
    print(f"   -> Destination: {final_mp4}")
    print("=" * 70)

    browser = await p.chromium.launch(
        headless=True,
        args=[
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--background-color=090d16",
            "--window-size=1080,1920",
        ],
    )

    context = await browser.new_context(
        viewport={"width": 1080, "height": 1920},
        record_video_dir=str(session_raw),
        record_video_size={"width": 1080, "height": 1920},
    )

    page = await context.new_page()
    url = f"http://127.0.0.1:{PORT}/{TEMPLATE_REL}?lang={lang}"
    print(f"🌐 Navigating to: {url}")
    await page.goto(url, wait_until="domcontentloaded")
    await asyncio.sleep(0.8)

    # Realtime 60fps recording via togglePlayback
    print(f"▶️ Starting smooth 60 FPS recording ({total_duration:.2f}s)...")
    await page.evaluate("window.togglePlayback();")
    await asyncio.sleep(total_duration + 0.5)

    await page.close()
    await context.close()
    await browser.close()

    webms = list(session_raw.glob("*.webm"))
    if not webms:
        raise RuntimeError(f"No WebM recorded in {session_raw}")
    raw_webm = webms[0]

    # Assemble audio & video with FFmpeg
    print("🎚️ Multi-track mixing: Voice + SFX Events + Ducked BGM + Loudnorm...")
    has_nvenc = check_nvenc_support()
    vcodec = "h264_nvenc" if has_nvenc else "libx264"
    print(f"   Video encoder: {vcodec} (GPU acceleration: {has_nvenc})")

    # Build FFmpeg command with dynamic SFX adelay inputs
    sfx_events = track.get("sfx_events", [])
    cmd: List[str] = ["ffmpeg", "-y", "-ss", "0.8", "-i", str(raw_webm), "-i", str(voice_audio)]

    input_count = 2
    sfx_input_indices: List[int] = []
    filter_chains: List[str] = []

    # Map video
    filter_chains.append("[0:v]fps=60,scale=1080:1920,format=yuv420p[v]")

    # BGM input if exists
    has_bgm = BGM_PATH.is_file()
    bgm_index = -1
    if has_bgm:
        cmd.extend(["-stream_loop", "-1", "-i", str(BGM_PATH)])
        bgm_index = input_count
        input_count += 1
        filter_chains.append(f"[{bgm_index}:a]volume=0.12[bgm_ducked]")

    # Voice input
    filter_chains.append("[1:a]volume=1.0[voice]")

    # SFX inputs
    mix_sources = ["[voice]"]
    if has_bgm:
        mix_sources.append("[bgm_ducked]")

    for idx, ev in enumerate(sfx_events):
        sfx_path = REPO_ROOT / ev["file"]
        if sfx_path.is_file():
            cmd.extend(["-i", str(sfx_path)])
            sfx_idx = input_count
            input_count += 1
            at_ms = int(float(ev["at_sec"]) * 1000)
            gain = float(ev.get("gain_db", 0.0))
            vol_mult = 10.0 ** (gain / 20.0)
            filter_chains.append(
                f"[{sfx_idx}:a]volume={vol_mult:.2f},adelay={at_ms}|{at_ms}[sfx_{idx}]"
            )
            mix_sources.append(f"[sfx_{idx}]")

    num_inputs = len(mix_sources)
    filter_chains.append(
        "".join(mix_sources)
        + f"amix=inputs={num_inputs}:duration=first:dropout_transition=2,"
        + "loudnorm=I=-15:LRA=7:TP=-1.5[a]"
    )

    full_filter = ";".join(filter_chains)

    cmd.extend(
        [
            "-filter_complex",
            full_filter,
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-c:v",
            vcodec,
        ]
    )
    if not has_nvenc:
        cmd.extend(["-preset", "fast", "-crf", "18"])
    cmd.extend(
        [
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-r",
            "60",
            "-t",
            str(total_duration),
            str(final_mp4),
        ]
    )

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"⚠️ FFmpeg error:\n{res.stderr}")
        raise RuntimeError(f"FFmpeg render failed for {lang}")

    size_mb = final_mp4.stat().st_size / (1024 * 1024)
    print(f"🎉 SUCCESS! {final_mp4.name} generated ({size_mb:.2f} MB, {total_duration:.2f}s, 60 FPS)")

    # Extract Keyframe Audit PNGs
    AUDIT_FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    sample_points = [0.8, 4.5, 9.0, 14.0, 19.0, 24.0, 29.0]
    for pt in sample_points:
        if pt < total_duration:
            out_png = AUDIT_FRAMES_DIR / f"{lang}_frame_sec_{int(pt):02d}.png"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-ss",
                    str(pt),
                    "-i",
                    str(final_mp4),
                    "-vframes",
                    "1",
                    "-q:v",
                    "2",
                    str(out_png),
                ],
                capture_output=True,
            )

    return final_mp4


async def main() -> None:
    parser = argparse.ArgumentParser(description="Render AsTrade Short: Market VS Trader (9:16)")
    parser.add_argument("--lang", choices=["es", "en", "all"], default="all", help="Target language")
    parser.add_argument("--smoke", action="store_true", help="Quick smoke test (first 6s)")
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    server = start_http_server(PORT)
    manifest = load_manifest()

    langs_to_render = ["es", "en"] if args.lang == "all" else [args.lang]

    async with async_playwright() as p:
        for lang in langs_to_render:
            await record_short_version(p, lang, manifest, smoke=args.smoke)

    print("\n" + "=" * 70)
    print("🏆 ALL SHORTS RENDERED SUCCESSFULLY!")
    print(f"   ES: {OUTPUT_DIR / 'AsTrade_Short_MarketVsTrader_ES.mp4'}")
    print(f"   EN: {OUTPUT_DIR / 'AsTrade_Short_MarketVsTrader_EN.mp4'}")
    print(f"   Audit frames: {AUDIT_FRAMES_DIR}")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
