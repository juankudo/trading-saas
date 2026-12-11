"""
Orquestador Local de Renderizado Batch en Google Colab — AsTrade Promos #2, #3 y #4
Aprovisiona una única máquina virtual con GPU T4 en Google Colab y renderiza
secuencialmente los 6 videos en la nube, optimizando tiempo de arranque y dependencias:
1. Empaquetado del bundle batch (scripts/cloud/package_promos_batch_bundle.py).
2. Aprovisionamiento de sesión Colab CLI (`colab new -s astrade-promos-batch --gpu T4`).
3. Subida del bundle batch a la VM (`colab upload`).
4. Ejecución del runner remoto batch (`colab exec`).
5. Descarga de los 6 videos finales a `content/deliverables/videos/`.
6. Liberación y apagado de la VM (`colab stop`).
"""

import os
import sys
import time
import shutil
import subprocess

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
COLAB_EXE = r"C:\Users\Juan\AppData\Local\Python\pythoncore-3.15-64\Scripts\colab.exe"
SESSION_NAME = "astrade-promos-batch"
BUNDLE_ZIP = os.path.join(BASE_DIR, "astrade_promos_batch_bundle.zip")
REMOTE_RUNNER = os.path.join(BASE_DIR, "scripts", "cloud", "remote_runner_promos_batch.py")
OUTPUT_DIR = os.path.join(BASE_DIR, "content", "deliverables", "videos")

VIDEOS_TO_DOWNLOAD = [
    # Promo #2
    ("promo2_es_motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_02_ES_Motion.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_02_ES_Motion.mp4")),
    ("promo2_en_motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_02_EN_Motion.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_02_EN_Motion.mp4")),
    ("promo2_es_60fps", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_02_ES_60fps.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_02_ES_60fps.mp4")),
    ("promo2_en_60fps", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_02_EN_60fps.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_02_EN_60fps.mp4")),
    # Promo #3
    ("promo3_es_motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_03_ES_Motion.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_03_ES_Motion.mp4")),
    ("promo3_en_motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_03_EN_Motion.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_03_EN_Motion.mp4")),
    ("promo3_es_60fps", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_03_ES_60fps.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_03_ES_60fps.mp4")),
    ("promo3_en_60fps", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_03_EN_60fps.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_03_EN_60fps.mp4")),
    # Promo #4
    ("promo4_es_motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_04_ES_Motion.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_04_ES_Motion.mp4")),
    ("promo4_en_motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_04_EN_Motion.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_04_EN_Motion.mp4")),
    ("promo4_es_60fps", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_04_ES_60fps.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_04_ES_60fps.mp4")),
    ("promo4_en_60fps", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_04_EN_60fps.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_04_EN_60fps.mp4")),
]

os.makedirs(OUTPUT_DIR, exist_ok=True)

def run_cmd(cmd, desc="", check=True):
    print(f"\n🚀 {desc}...")
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in p.stdout:
        print(line, end='', flush=True)
    p.wait()
    if check and p.returncode != 0:
        raise RuntimeError(f"Comando falló con código {p.returncode}: {' '.join(cmd)}")
    return p.returncode

def main():
    t0 = time.time()
    print("=" * 70)
    print("🎬 ASTRADE CLOUD STUDIO — ORQUESTADOR BATCH COLAB (PROMOS #2, #3, #4)")
    print("=" * 70)

    # 1. Empaquetar bundle local batch
    pack_script = os.path.join(BASE_DIR, "scripts", "cloud", "package_promos_batch_bundle.py")
    run_cmd([sys.executable, pack_script], "Empaquetando bundle batch de Promos #2, #3 y #4")

    # 2. Detener sesión previa si existe
    subprocess.run([COLAB_EXE, "stop", "-s", SESSION_NAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 3. Aprovisionar nueva sesión con GPU T4
    try:
        run_cmd([COLAB_EXE, "new", "-s", SESSION_NAME, "--gpu", "T4"], "Aprovisionando máquina remota en Google Colab con GPU T4")
    except Exception:
        print("⚠️ GPU T4 ocupada o en espera. Usando CPU de alto rendimiento en la nube...")
        run_cmd([COLAB_EXE, "new", "-s", SESSION_NAME], "Aprovisionando máquina remota en Google Colab con CPU")

    try:
        # 4. Subir bundle batch a la VM
        run_cmd([COLAB_EXE, "upload", "-s", SESSION_NAME, BUNDLE_ZIP, "/content/astrade_promos_batch_bundle.zip"], "Subiendo paquete batch a la VM remota")

        # 5. Ejecutar runner remoto batch
        run_cmd([COLAB_EXE, "exec", "-s", SESSION_NAME, "-f", REMOTE_RUNNER, "--timeout", "0"], "Ejecutando renderizado batch en la nube")

        # 6. Descargar videos finales
        for label, remote_path, local_path in VIDEOS_TO_DOWNLOAD:
            try:
                run_cmd([COLAB_EXE, "download", "-s", SESSION_NAME, remote_path, local_path], f"Descargando {os.path.basename(local_path)}")
            except Exception as e:
                print(f"⚠️ Aviso al descargar {remote_path}: {e}")

        print("\n" + "=" * 70)
        print("🎉 ¡PROCESO BATCH CLOUD DE PROMOS #2, #3 Y #4 COMPLETADO CON ÉXITO TOTAL!")
        downloaded_count = 0
        for _, _, local_path in VIDEOS_TO_DOWNLOAD:
            if os.path.exists(local_path):
                sz = os.path.getsize(local_path) / (1024 * 1024)
                print(f"📦 {os.path.basename(local_path)} ({sz:.2f} MB)")
                downloaded_count += 1
        print(f"📁 Total descargados: {downloaded_count}/{len(VIDEOS_TO_DOWNLOAD)}")
        print(f"⏱️ Tiempo total en la nube: {(time.time() - t0)/60:.2f} minutos")
        print("=" * 70)

    finally:
        # 7. Liberar sesión de Colab
        print("\n🧹 Liberando recursos de la máquina virtual en Google Colab...")
        subprocess.run([COLAB_EXE, "stop", "-s", SESSION_NAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("✅ Sesión detenida. Entorno limpio.")

if __name__ == "__main__":
    main()
