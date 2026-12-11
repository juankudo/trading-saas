"""
AsTrade Studio — Promo Evergreen Render Pipeline (TikTok & Instagram Reels 9:16)
Filmación a 60 FPS con Playwright y Ensamble Maestro en FFmpeg con Audio Ducking
Genera:
1. AsTrade_Promo_Evergreen_ES.mp4 (75s, 1080x1920, 60 FPS, voz es-MX-JorgeNeural)
2. AsTrade_Promo_Evergreen_EN.mp4 (77s, 1080x1920, 60 FPS, voz en-US-ChristopherNeural)
"""

import os
import sys
import json
import time
import shutil
import asyncio
import subprocess
import threading
import http.server
import socketserver
from playwright.async_api import async_playwright

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCRATCH_DIR = os.path.join(BASE_DIR, "scratch", "promo_evergreen")
AUDIO_DIR = os.path.join(SCRATCH_DIR, "audio")
RAW_DIR = os.path.join(SCRATCH_DIR, "raw")
OUTPUT_DIR = os.path.join(BASE_DIR, "content", "deliverables", "videos")
BG_MUSIC = os.path.join(BASE_DIR, "media", "video1_assets", "music", "happy-beats-business-moves-vol-1-by-ende-dot-app.mp3")

MANIFEST_PATH = os.path.join(AUDIO_DIR, "manifest_promo_evergreen.json")
TEMPLATE_REL = "content/templates/promo_evergreen_style.html"
PORT = 8089

os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def log_message(self, format, *args):
        pass

class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

def start_http_server():
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), QuietHandler)
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        print(f"[HTTP] Servidor local activo en http://127.0.0.1:{PORT}/")
        return server
    except Exception:
        print(f"[HTTP] Servidor en puerto {PORT} ya activo o en uso.")
        return None

def load_manifest():
    if not os.path.exists(MANIFEST_PATH):
        raise FileNotFoundError(f"Manifest no encontrado en: {MANIFEST_PATH}")
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

async def record_promo_version(p, lang, manifest):
    lang_data = manifest[lang if lang == "english" else "spanish"]
    duration = lang_data["total_duration"] + 1.2
    lang_code = "en" if lang == "english" else "es"
    voice_audio = os.path.join(AUDIO_DIR, f"promo_evergreen_{lang_code}_master_voice.mp3")
    output_mp4 = os.path.join(OUTPUT_DIR, f"AsTrade_Promo_Evergreen_{lang_code.upper()}.mp4")

    session_raw_dir = os.path.join(RAW_DIR, f"raw_{lang_code}")
    shutil.rmtree(session_raw_dir, ignore_errors=True)
    os.makedirs(session_raw_dir, exist_ok=True)

    print("\n" + "=" * 70)
    print(f"🎬 [PROMO EVERGREEN] Grabando Versión {lang_code.upper()} — 60 FPS (Duración: {duration:.2f}s)")
    print("   -> Resolución: 1080x1920 (9:16 Vertical)")
    print("   -> Estilo: Referencia YouTube Short (Fondo milimetrado, karaoke y 2.5D)")
    print("   -> Locución Neuronal y Música Duckeada")
    print("=" * 70)

    browser = await p.chromium.launch(
        headless=True,
        args=[
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--background-color=f8fafc",
            "--window-size=1080,1920",
            "--autoplay-policy=no-user-gesture-required"
        ]
    )

    context = await browser.new_context(
        viewport={"width": 1080, "height": 1920},
        record_video_dir=session_raw_dir,
        record_video_size={"width": 1080, "height": 1920}
    )

    page = await context.new_page()
    url = f"http://127.0.0.1:{PORT}/{TEMPLATE_REL}?lang={lang_code}"
    print(f"🌐 Navegando a: {url}")
    await page.goto(url, wait_until="domcontentloaded")
    await asyncio.sleep(1.2)

    # Iniciar animación y audio
    print(f"▶️ Disparando reproducción de línea de tiempo...")
    await page.evaluate("window.togglePlayback();")

    # Esperar duración completa
    await asyncio.sleep(duration)

    await page.close()
    await context.close()
    await browser.close()

    webms = [os.path.join(session_raw_dir, f) for f in os.listdir(session_raw_dir) if f.endswith(".webm")]
    if not webms:
        raise RuntimeError(f"No se encontró archivo WebM en {session_raw_dir}")
    raw_webm = webms[0]

    # Ensamble maestro en FFmpeg con Audio Ducking
    print(f"🎚️ Ensamblando video maestro con música y voz sincronizada...")
    
    # Audio ducking: música al 10%, voz al 100%
    mux_cmd = [
        "ffmpeg", "-y",
        "-ss", "1.2",
        "-i", raw_webm,
        "-i", voice_audio,
        "-stream_loop", "-1", "-i", BG_MUSIC,
        "-filter_complex",
        "[0:v]fps=60,scale=1080:1920,format=yuv420p[v];"
        "[2:a]volume=0.10[bgm];"
        "[1:a]volume=1.0[voice];"
        "[voice][bgm]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "[v]",
        "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-c:a", "aac", "-b:a", "256k",
        "-t", str(lang_data["total_duration"]),
        output_mp4
    ]

    res = subprocess.run(mux_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        print(f"⚠️ Error en FFmpeg mux: {res.stderr}")
        raise RuntimeError("Fallo en la codificación de FFmpeg")

    sz_mb = os.path.getsize(output_mp4) / (1024 * 1024)
    print(f"🎉 ¡VIDEO FINAL GENERADO CON ÉXITO! ({output_mp4}) — {sz_mb:.2f} MB")
    return output_mp4

async def main():
    print("=" * 70)
    print("🚀 ASTRADE PIPELINE: RENDERIZADO MAESTRO PROMO EVERGREEN")
    print("=" * 70)

    server = start_http_server()
    manifest = load_manifest()

    async with async_playwright() as p:
        # 1. Grabar versión en Español
        es_video = await record_promo_version(p, "spanish", manifest)
        # 2. Grabar versión en Inglés
        en_video = await record_promo_version(p, "english", manifest)

    print("\n" + "=" * 70)
    print("🏆 ENTREGABLES FINALES PROMO EVERGREEN DISPONIBLES:")
    print(f"   🇪🇸 Español: {es_video}")
    print(f"   🇬🇧 Inglés:  {en_video}")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main())
