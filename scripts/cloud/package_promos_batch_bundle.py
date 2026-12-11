"""
Empaquetador Ultra-Ligero por Lote para Google Colab — AsTrade Promos #2, #3 y #4
Empaqueta todo lo necesario para filmar y renderizar los 3 videos en la nube en 'astrade_promos_batch_bundle.zip'
"""

import os
import zipfile

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ZIP_NAME = os.path.join(BASE_DIR, "astrade_promos_batch_bundle.zip")

INCLUDE_FILES = [
    "content/templates/promo_video_02_calculator.html",
    "content/templates/promo_video_03_multiaccount.html",
    "content/templates/promo_video_04_ecosystem.html",
    "media/video1_assets/music/happy-beats-business-moves-vol-1-by-ende-dot-app.mp3",
    "scripts/render/render_promo_02.py",
    "scripts/render/render_promo_03.py",
    "scripts/render/render_promo_04.py",
    "scripts/cloud/remote_runner_promos_batch.py"
]

INCLUDE_DIRS = [
    "scratch/promo_02",
    "scratch/promo_03",
    "scratch/promo_04",
    "assets/logo"
]

def main():
    if os.path.exists(ZIP_NAME):
        try:
            os.remove(ZIP_NAME)
        except Exception:
            pass

    file_count = 0
    total_bytes = 0

    print("=" * 70)
    print("📦 EMPAQUETANDO BUNDLE POR LOTE PARA GOOGLE COLAB — PROMOS #2, #3, #4")
    print("=" * 70)

    with zipfile.ZipFile(ZIP_NAME, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for rel_file in INCLUDE_FILES:
            full_path = os.path.join(BASE_DIR, rel_file)
            if os.path.exists(full_path):
                zf.write(full_path, arcname=rel_file)
                file_count += 1
                total_bytes += os.path.getsize(full_path)
                print(f"  + [FILE] {rel_file}")
            else:
                print(f"  ⚠️ [WARN] Archivo no encontrado: {rel_file}")

        for rel_dir in INCLUDE_DIRS:
            full_dir = os.path.join(BASE_DIR, rel_dir)
            if not os.path.exists(full_dir):
                print(f"  ⚠️ [WARN] Directorio no encontrado: {rel_dir}")
                continue
            for root, dirs, files in os.walk(full_dir):
                for f in files:
                    if f.endswith(".pyc") or "__pycache__" in root or f.endswith(".tmp"):
                        continue
                    full_f = os.path.join(root, f)
                    arc = os.path.relpath(full_f, BASE_DIR)
                    zf.write(full_f, arcname=arc)
                    file_count += 1
                    total_bytes += os.path.getsize(full_f)
                    print(f"  + [DIR]  {arc}")

    zip_mb = os.path.getsize(ZIP_NAME) / (1024 * 1024)
    print("\n" + "─" * 70)
    print(f"✅ Paquete por lote creado con éxito: {ZIP_NAME}")
    print(f"📁 Total de archivos: {file_count}")
    print(f"📦 Tamaño total: {zip_mb:.2f} MB")
    print("=" * 70)

if __name__ == "__main__":
    main()
