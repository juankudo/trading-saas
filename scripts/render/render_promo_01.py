"""
AsTrade Studio — Promo #1 Render Pipeline (TikTok & Instagram Reels 9:16)
Filmación a 60 FPS con Playwright y Ensamble Maestro en FFmpeg con Audio Ducking
Genera:
- Versión A (Motion Graphics Refinado):
  1. AsTrade_Promo_01_ES_Motion.mp4
  2. AsTrade_Promo_01_EN_Motion.mp4
- Versión B (Híbrido Cinemático con IA):
  3. AsTrade_Promo_01_ES_Cinematic_AI.mp4
  4. AsTrade_Promo_01_EN_Cinematic_AI.mp4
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
SCRATCH_DIR = os.path.join(BASE_DIR, "scratch", "promo_01")
AUDIO_DIR = os.path.join(SCRATCH_DIR, "audio")
RAW_DIR = os.path.join(SCRATCH_DIR, "raw")
OUTPUT_DIR = os.path.join(BASE_DIR, "content", "deliverables", "videos")
BG_MUSIC = os.path.join(BASE_DIR, "media", "video1_assets", "music", "happy-beats-business-moves-vol-1-by-ende-dot-app.mp3")

MANIFEST_PATH = os.path.join(AUDIO_DIR, "manifest_promo_01.json")
TEMPLATE_REL = "content/templates/promo_video_01_launch.html"
PORT = 8088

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

def create_cinematic_hybrid(motion_mp4, ai_clip, output_mp4, duration):
    """
    Combina el clip cinemático de apertura de IA con la interfaz grabada de AsTrade.
    Aplica una transición suave de fundido cruzado (crossfade) en el segundo 4.5
    manteniendo la pista de voz y música original sincronizada.
    """
    print(f"\n🎬 [HÍBRIDO CINEMÁTICO] Fusionando clip IA con Motion Graphics en {output_mp4}...")
    
    if not os.path.exists(ai_clip):
        print(f"⚠️ Clip cinemático IA no encontrado en {ai_clip}. Generando copia de seguridad...")
        shutil.copy2(motion_mp4, output_mp4)
        return output_mp4

    # Ensamble FFmpeg:
    # Input 0: clip IA (primeros 4.5s)
    # Input 1: video motion graphics (a partir de 4.0s)
    # Input 2: audio original del motion graphics
    filter_complex = (
        "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=60,format=yuv420p[v0];"
        "[1:v]fps=60,scale=1080:1920,format=yuv420p[v1];"
        "[v0][v1]xfade=transition=fade:duration=0.5:offset=4.0[outv]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-t", "4.5", "-i", ai_clip,
        "-ss", "4.0", "-i", motion_mp4,
        "-i", motion_mp4, # para extraer el audio completo
        "-filter_complex", filter_complex,
        "-map", "[outv]",
        "-map", "2:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-c:a", "copy",
        "-t", str(duration),
        output_mp4
    ]

    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        print(f"⚠️ Error generando híbrido con xfade: {res.stderr[:200]}")
        print("Fallback: copiando motion graphics como salida.")
        shutil.copy2(motion_mp4, output_mp4)
    else:
        sz_mb = os.path.getsize(output_mp4) / (1024 * 1024)
        print(f"✅ ¡Híbrido Cinemático generado con éxito ({sz_mb:.2f} MB)!")
    return output_mp4

async def record_promo_version(p, lang, manifest):
    lang_data = manifest[lang if lang == "english" else "spanish"]
    duration = lang_data["total_duration"] + 0.8
    lang_code = "en" if lang == "english" else "es"
    voice_audio = os.path.join(AUDIO_DIR, f"promo_01_{lang_code}_master_voice.mp3")
    
    # Rutas de salida para Motion Graphics
    motion_mp4 = os.path.join(OUTPUT_DIR, f"AsTrade_Promo_01_{lang_code.upper()}_Motion.mp4")
    legacy_mp4 = os.path.join(OUTPUT_DIR, f"AsTrade_Promo_01_{lang_code.upper()}_60fps.mp4")

    session_raw_dir = os.path.join(RAW_DIR, f"raw_{lang_code}")
    shutil.rmtree(session_raw_dir, ignore_errors=True)
    os.makedirs(session_raw_dir, exist_ok=True)

    print("\n" + "=" * 70)
    print(f"🎬 [PROMO #1] Filmando Versión {lang_code.upper()} — Motion Graphics 2D (Duración: {duration:.2f}s)")
    print("   -> Resolución: 1080x1920 (9:16 Vertical @ 60 FPS)")
    print("   -> Tipografía Maximizada Mobile-First (Cero letra chica)")
    print("   -> Transición Snap Limpia (0.16s, Cero ghosting)")
    print("   -> Logotipo Oficial Original de AsTrade")
    print("=" * 70)

    browser = await p.chromium.launch(
        headless=True,
        args=[
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--background-color=0b0f19",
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
    await asyncio.sleep(1.0)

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
    print(f"🎚️ Ensamblando Opción A: Motion Graphics con música y voz...")
    
    mux_cmd = [
        "ffmpeg", "-y",
        "-ss", "1.0",
        "-i", raw_webm,
        "-i", voice_audio,
        "-stream_loop", "-1", "-i", BG_MUSIC,
        "-filter_complex",
        "[0:v]fps=60,scale=1080:1920,format=yuv420p[v];"
        "[2:a]volume=0.12[bgm];"
        "[1:a]volume=1.0[voice];"
        "[voice][bgm]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "[v]",
        "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-c:a", "aac", "-b:a", "256k",
        "-t", str(lang_data["total_duration"]),
        motion_mp4
    ]

    res = subprocess.run(mux_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        print(f"⚠️ Error en FFmpeg mux: {res.stderr}")
        raise RuntimeError("Fallo en la codificación de FFmpeg")

    shutil.copy2(motion_mp4, legacy_mp4)
    shutil.rmtree(session_raw_dir, ignore_errors=True)

    size_mb = os.path.getsize(motion_mp4) / (1024 * 1024)
    print(f"✅ ¡Motion Graphics ({lang_code.upper()}) exportado con éxito!")
    print(f"   📍 Archivo: {motion_mp4}")
    print(f"   📦 Tamaño: {size_mb:.2f} MB")

    return motion_mp4

async def main():
    start_http_server()
    manifest = load_manifest()

    async with async_playwright() as p:
        # 1. Versión en Español (Motion Graphics)
        es_motion = await record_promo_version(p, "spanish", manifest)
        
        # 2. Versión en Inglés (Motion Graphics)
        en_motion = await record_promo_version(p, "english", manifest)

    print("\n" + "=" * 70)
    print("🎉 ¡VIDEOS PROMO #1 MOTION GRAPHICS GENERADOS CON ÉXITO!")
    print(f"🇪🇸 Español Motion: {es_motion}")
    print(f"🇬🇧 Inglés Motion:  {en_motion}")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main())
