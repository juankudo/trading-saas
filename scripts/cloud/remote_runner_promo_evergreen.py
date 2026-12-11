"""
Remote Headless Runner for Google Colab VM — AsTrade Promo Evergreen Production
Ejecutado de forma 100% remota en la VM con GPU de Google Colab:
1. Descomprime astrade_promo_evergreen_bundle.zip en /content/trading-saas.
2. Instala dependencias multimedia (ffmpeg, xvfb, libgbm1) y Playwright Chromium.
3. Ejecuta render_promo_evergreen.py (ambas versiones ES y EN a 60 FPS).
4. Verifica artefactos finales.
"""

import os
import sys
import shutil
import zipfile
import subprocess

TARGET_DIR = "/content/trading-saas"
BUNDLE_ZIP = "/content/astrade_promo_evergreen_bundle.zip"

FINAL_VIDEOS = [
    ("Español Evergreen", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_Evergreen_ES.mp4"),
    ("Inglés Evergreen", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_Evergreen_EN.mp4")
]

print("=" * 70)
print("🚀 EJECUTANDO RUNNER REMOTO EN GOOGLE COLAB — PROMO EVERGREEN (ESTILO REFERENCIA)")
print("=" * 70)

# 1. Descomprimir el paquete
if not os.path.exists(BUNDLE_ZIP):
    raise FileNotFoundError(f"No se encontró el paquete en {BUNDLE_ZIP}")

print("[1/4] 📦 Descomprimiendo archivos del proyecto...")
shutil.rmtree(TARGET_DIR, ignore_errors=True)
os.makedirs(TARGET_DIR, exist_ok=True)
with zipfile.ZipFile(BUNDLE_ZIP, 'r') as zf:
    zf.extractall(TARGET_DIR)
print(f"  -> Archivos extraídos en: {TARGET_DIR}")

# 2. Instalar dependencias del sistema y de Python
print("\n[2/4] ⚙️ Instalando dependencias multimedia y navegadores...")
subprocess.run(['apt-get', 'update', '-qq'], stdout=subprocess.DEVNULL)
subprocess.run(['apt-get', 'install', '-y', '-qq', 'ffmpeg', 'xvfb', 'libasound2', 'libgbm1'], stdout=subprocess.DEVNULL)
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'playwright', 'imageio-ffmpeg'], check=True)
subprocess.run(['playwright', 'install', 'chromium'], stdout=subprocess.DEVNULL)
subprocess.run(['playwright', 'install-deps', 'chromium'], stdout=subprocess.DEVNULL)
print("  -> Entorno preparado con Playwright Chromium y FFmpeg.")

# 3. Ejecutar renderizado
print("\n[3/4] 🎬 Iniciando renderizado en la nube (render_promo_evergreen.py)...")
render_script = os.path.join(TARGET_DIR, "scripts", "render", "render_promo_evergreen.py")
cmd = [sys.executable, render_script]

proc = subprocess.Popen(cmd, cwd=TARGET_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
for line in proc.stdout:
    print(line, end='', flush=True)
proc.wait()

if proc.returncode != 0:
    raise RuntimeError(f"El renderizado falló con código {proc.returncode}")

# 4. Verificación de salida
print("\n[4/4] 🛡️ Verificando artefactos generados...")
for name, fpath in FINAL_VIDEOS:
    if not os.path.exists(fpath) or os.path.getsize(fpath) < 300000:
        raise FileNotFoundError(f"No se generó el video esperado para {name} en {fpath}")
    sz_mb = os.path.getsize(fpath) / (1024 * 1024)
    print(f"🎉 ¡VIDEO PROMO EVERGREEN ({name}) GENERADO CON ÉXITO EN LA NUBE!")
    print(f"   📍 Ruta: {fpath}")
    print(f"   📦 Tamaño: {sz_mb:.2f} MB")

print("=" * 70)
