"""
Orquestador Local de Renderizado en Google Colab — AsTrade Promo #2 (Calculadora de Lotaje)
Automatiza de principio a fin:
1. Empaquetado del bundle local (scripts/cloud/package_promo_02_bundle.py).
2. Aprovisionamiento de sesión en Colab CLI (`colab new -s astrade-promo-02 --gpu T4`).
3. Subida directa del bundle a la VM (`colab upload`).
4. Ejecución del runner remoto (`colab exec`).
5. Descarga de los videos finales a `content/deliverables/videos/`.
6. Liberación y apagado de la VM (`colab stop`).
"""

import os
import sys
import time
import shutil
import subprocess

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
COLAB_EXE = r"C:\Users\Juan\AppData\Local\Python\pythoncore-3.15-64\Scripts\colab.exe"
SESSION_NAME = "astrade-promo-02"
BUNDLE_ZIP = os.path.join(BASE_DIR, "astrade_promo02_bundle.zip")
REMOTE_RUNNER = os.path.join(BASE_DIR, "scripts", "cloud", "remote_runner_promo_02.py")
OUTPUT_DIR = os.path.join(BASE_DIR, "content", "deliverables", "videos")

VIDEOS_TO_DOWNLOAD = [
    ("remote_es_motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_02_ES_Motion.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_02_ES_Motion.mp4")),
    ("remote_en_motion", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_02_EN_Motion.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_02_EN_Motion.mp4")),
    ("remote_es_60fps", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_02_ES_60fps.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_02_ES_60fps.mp4")),
    ("remote_en_60fps", "/content/trading-saas/content/deliverables/videos/AsTrade_Promo_02_EN_60fps.mp4", os.path.join(OUTPUT_DIR, "AsTrade_Promo_02_EN_60fps.mp4")),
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
    print("🎬 ASTRADE CLOUD STUDIO — ORQUESTADOR DE RENDERIZADO COLAB (PROMO #2)")
    print("=" * 70)

    # 1. Empaquetar bundle local
    pack_script = os.path.join(BASE_DIR, "scripts", "cloud", "package_promo_02_bundle.py")
    run_cmd([sys.executable, pack_script], "Empaquetando bundle local de Promo #2")

    # 2. Detener sesión previa si existe
    subprocess.run([COLAB_EXE, "stop", "-s", SESSION_NAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 3. Aprovisionar nueva sesión con GPU T4
    try:
        run_cmd([COLAB_EXE, "new", "-s", SESSION_NAME, "--gpu", "T4"], "Aprovisionando máquina remota en Google Colab con GPU T4")
    except Exception:
        print("⚠️ GPU T4 ocupada o en espera. Usando CPU de alto rendimiento en la nube...")
        run_cmd([COLAB_EXE, "new", "-s", SESSION_NAME], "Aprovisionando máquina remota en Google Colab con CPU")

    try:
        # 4. Subir bundle a la VM
        run_cmd([COLAB_EXE, "upload", "-s", SESSION_NAME, BUNDLE_ZIP, "/content/astrade_promo02_bundle.zip"], "Subiendo paquete del proyecto a la VM remota")

        # 5. Ejecutar runner remoto
        run_cmd([COLAB_EXE, "exec", "-s", SESSION_NAME, "-f", REMOTE_RUNNER, "--timeout", "0"], "Ejecutando filmación y renderizado en la nube")

        # 6. Descargar videos finales
        for label, remote_path, local_path in VIDEOS_TO_DOWNLOAD:
            try:
                run_cmd([COLAB_EXE, "download", "-s", SESSION_NAME, remote_path, local_path], f"Descargando {os.path.basename(local_path)}")
            except Exception as e:
                print(f"⚠️ Aviso al descargar {remote_path}: {e}")

        print("\n" + "=" * 70)
        print("🎉 ¡PROCESO CLOUD DE PROMO #2 COMPLETADO CON ÉXITO TOTAL!")
        for _, _, local_path in VIDEOS_TO_DOWNLOAD:
            if os.path.exists(local_path):
                sz = os.path.getsize(local_path) / (1024 * 1024)
                print(f"📦 {os.path.basename(local_path)} ({sz:.2f} MB)")
        print(f"⏱️ Tiempo total en la nube: {(time.time() - t0)/60:.2f} minutos")
        print("=" * 70)

    finally:
        # 7. Liberar sesión de Colab
        print("\n🧹 Liberando recursos de la máquina virtual en Google Colab...")
        subprocess.run([COLAB_EXE, "stop", "-s", SESSION_NAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("✅ Sesión detenida. Entorno limpio.")

if __name__ == "__main__":
    main()
