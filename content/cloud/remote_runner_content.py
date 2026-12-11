"""Runner remoto de filmación y renderizado en Google Colab GPU T4 — AsTrade Content Pipeline.

Diseñado para ejecutarse dentro del entorno de máquina virtual Ubuntu Linux de Google Colab
(mediante `colab.exe exec` o ejecución directa en celda interactiva de Jupyter).

Responsabilidades:
1. Descomprime `astrade_content_bundle.zip` si se invoca desde la raíz de Colab.
2. Instala dependencias del sistema (FFmpeg, Xvfb, librerías gráficas) y Playwright Chromium.
3. Inicia servidor HTTP local liviano para servir la plantilla HTML5 9:16 sin restricciones CORS.
4. Graba el canvas vertical 9:16 (1080x1920) a 60 FPS con Playwright Chromium en modo headless.
5. Mezcla video + voz neural + BGM con ducking al 12% mediante FFmpeg acelerado por GPU (NVENC / T4).
6. Genera carruseles 4:5 y 1:1 con Pillow y organiza los entregables finales en `content/deliverables/`.
"""

import argparse
import asyncio
import http.server
import json
import os
import shutil
import socketserver
import subprocess
import sys
import threading
import time
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Rutas estándar en Google Colab
COLAB_ROOT = Path("/content")
VM_PROJECT_DIR = COLAB_ROOT / "trading-saas"
VM_BUNDLE_ZIP = COLAB_ROOT / "astrade_content_bundle.zip"

# Detección de ruta base dinámica
_script_dir = Path(__file__).resolve().parent
_content_dir = _script_dir.parent
if str(_content_dir) not in sys.path:
    sys.path.insert(0, str(_content_dir))


def is_running_in_colab() -> bool:
    """Verifica si el entorno actual es Google Colab."""
    return os.path.exists("/content") or "COLAB_GPU" in os.environ or "google.colab" in sys.modules


def unpack_bundle_if_needed(target_dir: Path, bundle_zip: Path):
    """Extrae el bundle ZIP en el directorio de trabajo de la VM si está presente."""
    if bundle_zip.exists():
        print(f"[1/6] 📦 Descomprimiendo bundle {bundle_zip}...")
        target_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(bundle_zip, "r") as zf:
            zf.extractall(target_dir)
        print(f"  -> Archivos extraídos en: {target_dir}")
    else:
        print(f"ℹ️ Bundle {bundle_zip} no encontrado; usando directorio existente: {target_dir}")


def install_colab_dependencies():
    """Instala dependencias del sistema operativo Linux y de Python en Colab."""
    if not is_running_in_colab() and sys.platform == "win32":
        print("ℹ️ Entorno Windows detectado; omitiendo instalación de paquetes apt.")
        return

    print("\n[2/6] ⚙️ Instalando dependencias del sistema y Playwright en Ubuntu...")
    # 1. Apt-get para multimedia y Xvfb
    try:
        subprocess.run(["apt-get", "update", "-qq"], stdout=subprocess.DEVNULL)
        subprocess.run(
            ["apt-get", "install", "-y", "-qq", "ffmpeg", "xvfb", "libasound2", "libgbm1", "fonts-dejavu-core"],
            stdout=subprocess.DEVNULL,
        )
    except Exception as e:
        print(f"⚠️ Advertencia en instalación de paquetes apt: {e}")

    # 2. Python packages
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-q",
            "playwright", "imageio-ffmpeg", "mutagen", "Pillow", "edge-tts"
        ], check=True)
        subprocess.run(["playwright", "install", "chromium"], stdout=subprocess.DEVNULL)
        subprocess.run(["playwright", "install-deps", "chromium"], stdout=subprocess.DEVNULL)
        print("  -> Playwright Chromium y dependencias listas.")
    except Exception as e:
        print(f"⚠️ Advertencia al instalar dependencias de Python: {e}")


class LocalFileServer:
    """Servidor HTTP en hilo secundario para servir templates y assets sin restricciones CORS."""

    def __init__(self, directory: Path, port: int = 8099):
        self.directory = directory
        self.port = port
        self.httpd = None
        self.thread = None

    def start(self):
        handler = lambda *args: http.server.SimpleHTTPRequestHandler(*args, directory=str(self.directory))
        # Permitir reutilización de dirección
        socketserver.TCPServer.allow_reuse_address = True
        self.httpd = socketserver.TCPServer(("127.0.0.1", self.port), handler)
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        print(f"  -> Servidor local HTTP iniciado en http://127.0.0.1:{self.port}")

    def stop(self):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
            print("  -> Servidor local HTTP detenido.")


def check_nvenc_available() -> bool:
    """Detecta si FFmpeg tiene soporte para aceleración de hardware por GPU NVIDIA (NVENC)."""
    try:
        res = subprocess.run(["ffmpeg", "-encoders"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        return "h264_nvenc" in res.stdout
    except Exception:
        return False


def assemble_video_with_audio_ducking(
    raw_video_path: Path,
    voice_audio_path: Path,
    bgm_audio_path: Path,
    output_mp4_path: Path,
    bgm_volume: float = 0.12,
    fade_duration: float = 1.5,
) -> Path:
    """Ensambla el master MP4 vertical 9:16 con audio ducking institucional usando FFmpeg."""
    print(f"\n[4/6] 🎛️ Mezclando video y audio con ducking al {int(bgm_volume*100)}%...")
    output_mp4_path.parent.mkdir(parents=True, exist_ok=True)

    has_nvenc = check_nvenc_available()
    vcodec = "h264_nvenc" if has_nvenc else "libx264"
    print(f"  -> Encoder de video seleccionado: {vcodec} (GPU T4: {has_nvenc})")

    # Filtro de audio ducking: voz al 100%, música al 12% con mezcla limpia
    filter_complex = (
        f"[1:a]volume=1.0[voice];"
        f"[2:a]volume={bgm_volume}[bgm];"
        f"[voice][bgm]amix=inputs=2:duration=first:dropout_transition={fade_duration}[aout]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", str(raw_video_path),
        "-i", str(voice_audio_path),
        "-i", str(bgm_audio_path),
        "-filter_complex", filter_complex,
        "-map", "0:v:0",
        "-map", "[aout]",
        "-c:v", vcodec,
        "-r", "60",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        str(output_mp4_path)
    ]

    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        if vcodec != "libx264":
            print(f"⚠️ Fallo en mezcla FFmpeg con {vcodec}, reintentando con libx264 estándar...")
            cmd[cmd.index(vcodec)] = "libx264"
            proc2 = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if proc2.returncode != 0:
                raise RuntimeError(f"Error en FFmpeg: {proc2.stderr[-500:]}")
        else:
            raise RuntimeError(f"Error en FFmpeg con libx264: {proc.stderr[-500:]}")

    size_mb = output_mp4_path.stat().st_size / (1024 * 1024)
    print(f"  -> Video final ensamblado con éxito: {output_mp4_path} ({size_mb:.2f} MB)")
    return output_mp4_path


# Alias institucional para assemble_video_with_audio_ducking
build_master_video = assemble_video_with_audio_ducking


async def film_vertical_short_playwright(
    template_url: str,
    duration_seconds: float,
    temp_video_dir: Path,
) -> Path:
    """Filma el canvas vertical 9:16 (1080x1920) a 60 FPS con Playwright Chromium."""
    from playwright.async_api import async_playwright

    temp_video_dir.mkdir(parents=True, exist_ok=True)
    print(f"[3/6] 🎥 Filmando canvas vertical 9:16 en Playwright ({duration_seconds:.1f}s)...")

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--autoplay-policy=no-user-gesture-required",
            ]
        )

        context = await browser.new_context(
            viewport={"width": 1080, "height": 1920},
            device_scale_factor=1.0,
            record_video_dir=str(temp_video_dir),
            record_video_size={"width": 1080, "height": 1920},
            record_video_fps=60,
        )

        page = await context.new_page()
        await page.goto(template_url, wait_until="networkidle")
        await page.wait_for_timeout(500)

        # Iniciar reproducción si el template soporta window.togglePlayback()
        await page.evaluate("() => { if (window.togglePlayback) window.togglePlayback(); }")

        # Grabar la duración del short
        total_ms = int(duration_seconds * 1000)
        await page.wait_for_timeout(total_ms)

        await page.close()
        await context.close()
        await browser.close()

    # Buscar el archivo de video generado por Playwright (.webm o .mp4)
    recorded_files = list(temp_video_dir.glob("*.webm")) + list(temp_video_dir.glob("*.mp4"))
    if not recorded_files:
        raise FileNotFoundError(f"No se encontró video grabado en {temp_video_dir}")

    # Retornar el archivo más reciente
    latest_video = max(recorded_files, key=lambda f: f.stat().st_mtime)
    print(f"  -> Toma grabada por Playwright: {latest_video} ({latest_video.stat().st_size / 1024:.1f} KB)")
    return latest_video


def run_pipeline(content_dir: Path) -> Dict[str, Any]:
    """Ejecuta el pipeline completo de filmación, renderizado y generación de carruseles."""
    print("=" * 70)
    print("🎬 ASTRADE CLOUD PIPELINE — RUNNER REMOTO EN GOOGLE COLAB")
    print("=" * 70)

    # 1. Comprobar o descomprimir bundle si estamos en /content
    if is_running_in_colab() and VM_BUNDLE_ZIP.exists():
        unpack_bundle_if_needed(VM_PROJECT_DIR, VM_BUNDLE_ZIP)
        if (VM_PROJECT_DIR / "content").exists():
            content_dir = VM_PROJECT_DIR / "content"

    # 2. Instalar dependencias en Ubuntu
    install_colab_dependencies()

    # Iniciar servidor local
    server = LocalFileServer(content_dir, port=8099)
    server.start()

    results: Dict[str, Any] = {
        "status": "success",
        "videos": [],
        "carousels": [],
        "timestamp": time.time(),
    }

    try:
        # Importar dinámicamente generadores locales
        from engine.carousel_generator import CarouselGenerator
        from engine.script_generator import ScriptGenerator

        # 3. Generar Carruseles en 4:5 y 1:1
        print("\n[3/6] 🎨 Generando lote inicial de carruseles institucionales (4:5 y 1:1)...")
        script_gen = ScriptGenerator()
        carousel_gen = CarouselGenerator(output_dir=content_dir / "deliverables" / "carousels")

        package_1 = script_gen.generate_package(day=2)  # Drawdown Trailing
        slides_4_5 = carousel_gen.generate_carousel(package_1, content_id="content_01_drawdown", aspect_ratio="4:5")
        slides_1_1 = carousel_gen.generate_carousel(package_1, content_id="content_01_drawdown", aspect_ratio="1:1")
        results["carousels"].extend([str(p) for p in slides_4_5 + slides_1_1])
        print(f"  -> {len(slides_4_5)} láminas 4:5 y {len(slides_1_1)} láminas 1:1 generadas.")

        # 4. Filmación y Renderizado de Video Vertical 9:16
        template_url = "http://127.0.0.1:8099/templates/video_template_9_16.html"
        temp_rec_dir = content_dir / "temp_recordings"
        final_video_dir = content_dir / "deliverables" / "videos"
        final_video_dir.mkdir(parents=True, exist_ok=True)

        # Duración de muestra del short
        sample_duration = 32.0

        # Filmar con Playwright
        raw_video = asyncio.run(film_vertical_short_playwright(template_url, sample_duration, temp_rec_dir))

        # Audio institucional y BGM
        bgm_path = content_dir / "assets" / "music" / "happy-beats-business-moves-vol-1-by-ende-dot-app.mp3"
        
        # Audio de voz: si no existe un mp3 previo, sintetizar uno rápido con edge-tts
        voice_audio = content_dir / "assets" / "audio_voice_sample.mp3"
        if not voice_audio.exists():
            print("  -> Generando audio de voz de muestra para el short...")
            subprocess.run([
                "edge-tts",
                "--voice", "es-MX-JorgeNeural",
                "--text", "El 90% de los traders pierden su prueba de fondeo por el Drawdown Trailing. AsTrade audita tu riesgo en tiempo real en astradehub.com",
                "--write-media", str(voice_audio)
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        final_mp4 = final_video_dir / "AsTrade_Short_01_Drawdown_1080p.mp4"
        if raw_video.exists() and voice_audio.exists() and bgm_path.exists():
            assembled_mp4 = assemble_video_with_audio_ducking(
                raw_video_path=raw_video,
                voice_audio_path=voice_audio,
                bgm_audio_path=bgm_path,
                output_mp4_path=final_mp4,
                bgm_volume=0.12,
            )
            results["videos"].append(str(assembled_mp4))

        # Limpieza de temporales
        shutil.rmtree(temp_rec_dir, ignore_errors=True)

    finally:
        server.stop()

    print("\n" + "=" * 70)
    print("🎉 PIPELINE REMOTO EN COLAB COMPLETADO")
    print(f"   * Videos generados: {len(results['videos'])}")
    print(f"   * Carruseles generados: {len(results['carousels'])}")
    print("=" * 70)
    return results


def main():
    parser = argparse.ArgumentParser(description="AsTrade Colab GPU T4 Remote Runner")
    parser.add_argument("--content-dir", type=str, default=str(_content_dir), help="Ruta al directorio content")
    parser.add_argument("--dry-run", action="store_true", help="Comprueba entorno y dependencias sin filmar")
    args = parser.parse_args()

    content_path = Path(args.content_dir)

    if args.dry_run:
        print("🔍 Modo Dry-Run activado: comprobando entorno Colab...")
        print(f"  * Colab detectado: {is_running_in_colab()}")
        print(f"  * NVENC disponible: {check_nvenc_available()}")
        print(f"  * Directorio content: {content_path}")
        return

    run_pipeline(content_path)


if __name__ == "__main__":
    main()
