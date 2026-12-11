"""
Remote Headless Batch Runner for Google Colab VM — AsTrade Promos #2, #3, #4 Production
Ejecutado de forma 100% remota en la VM con GPU de Google Colab:
1. Descomprime astrade_promos_batch_bundle.zip en /content/trading-saas.
2. Instala dependencias multimedia (ffmpeg, xvfb, libgbm1) y Playwright Chromium una sola vez.
3. Ejecuta secuencialmente render_promo_02.py, render_promo_03.py y render_promo_04.py.
4. Verifica los 6 artefactos finales (ES y EN para cada promo).
"""

import os
import sys
import shutil
import zipfile
import subprocess

TARGET_DIR = "/content/trading-saas"
BUNDLE_ZIP = "/content/astrade_promos_batch_bundle.zip"

FINAL_VIDEOS = [
    ("Promo #2 ES Motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_02_ES_Motion.mp4"),
    ("Promo #2 EN Motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_02_EN_Motion.mp4"),
    ("Promo #3 ES Motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_03_ES_Motion.mp4"),
    ("Promo #3 EN Motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_03_EN_Motion.mp4"),
    ("Promo #4 ES Motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_04_ES_Motion.mp4"),
    ("Promo #4 EN Motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_04_EN_Motion.mp4"),
]

RENDER_SCRIPTS = [
    ("Promo #2 (Calculadora)", os.path.join(TARGET_DIR, "scripts", "render", "render_promo_02.py")),
    ("Promo #3 (Bitácora)", os.path.join(TARGET_DIR, "scripts", "render", "render_promo_03.py")),
    ("Promo #4 (Ecosistema)", os.path.join(TARGET_DIR, "scripts", "render", "render_promo_04.py")),
]

print("=" * 70)
print("🚀 EJECUTANDO RUNNER REMOTO BATCH EN GOOGLE COLAB — PROMOS #2, #3, #4")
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

# 3. Ejecutar renderizados secuencialmente
print("\n[3/4] 🎬 Iniciando renderizados secuenciales en la nube...")
for name, script_path in RENDER_SCRIPTS:
    print("\n" + "─" * 70)
    print(f"▶️ Ejecutando renderizado: {name}")
    print("─" * 70)
    cmd = [sys.executable, script_path]
    proc = subprocess.Popen(cmd, cwd=TARGET_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in proc.stdout:
        print(line, end='', flush=True)
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"El renderizado de {name} falló con código {proc.returncode}")

# 4. Verificación de salida
print("\n[4/4] 🛡️ Verificando artefactos generados...")
all_ok = True
for name, fpath in FINAL_VIDEOS:
    if not os.path.exists(fpath) or os.path.getsize(fpath) < 300000:
        print(f"❌ Falta o está vacío: {name} en {fpath}")
        all_ok = False
    else:
        sz_mb = os.path.getsize(fpath) / (1024 * 1024)
        print(f"✅ {name}: {sz_mb:.2f} MB ({fpath})")

if not all_ok:
    raise FileNotFoundError("Al menos un video no se generó correctamente en el renderizado batch.")

print("\n" + "=" * 70)
print("🎉 ¡TODOS LOS VIDEOS (PROMOS #2, #3, #4) GENERADOS CON ÉXITO EN LA NUBE!")
print("=" * 70)
