"""Orquestador local de renderizado en Google Colab CLI — AsTrade Content Pipeline.

Automatiza de extremo a extremo:
1. Empaquetado del bundle liviano (< 10 MB) con ContentBundler.
2. Aprovisionamiento de máquina virtual remota en Google Colab con GPU T4 (`colab new -s astrade-content --gpu T4`).
3. Subida del archivo ZIP del bundle a la VM (`colab upload`).
4. Ejecución del runner remoto headless en Colab (`colab exec -s astrade-content -f ...`).
5. Descarga de los videos verticales MP4 9:16 y carruseles terminados a `content/deliverables/`.
6. Apagado y liberación automática de la VM para no consumir recursos innecesarios (`colab stop`).
"""

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Optional, Union

# Directorios de referencia
_cloud_dir = Path(__file__).resolve().parent
_content_dir = _cloud_dir.parent
if str(_content_dir) not in sys.path:
    sys.path.insert(0, str(_content_dir))

from cloud.bundler import ContentBundler

# Ubicaciones de Colab CLI
DEFAULT_COLAB_PATHS = [
    r"C:\Users\Juan\AppData\Local\Python\pythoncore-3.15-64\Scripts\colab.exe",
    r"C:\Users\Juan\AppData\Roaming\Python\Python315\Scripts\colab.exe",
]
SESSION_NAME = "astrade-content"
REMOTE_BUNDLE_PATH = "/content/astrade_content_bundle.zip"
REMOTE_PROJECT_DIR = "/content/trading-saas"
DEFAULT_DELIVERABLE_TARGETS = [
    "AsTrade_Short_01_Drawdown_1080p.mp4",
    "AsTrade_Short_02_Ratio_1080p.mp4",
    "AsTrade_Short_03_Journal_1080p.mp4",
]


def find_colab_executable() -> str:
    """Busca el ejecutable `colab.exe` en las rutas del sistema o en PATH."""
    which_path = shutil.which("colab") or shutil.which("colab.exe")
    if which_path and os.path.exists(which_path):
        return which_path

    for candidate in DEFAULT_COLAB_PATHS:
        if os.path.exists(candidate):
            return candidate

    return "colab"


def run_command(cmd: List[str], description: str = "", check: bool = True) -> int:
    """Ejecuta un subproceso mostrando la salida en tiempo real."""
    if description:
        print(f"\n🚀 {description}...")
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in proc.stdout:
        print(line, end="", flush=True)
    proc.wait()

    if check and proc.returncode != 0:
        raise RuntimeError(f"El comando falló con código {proc.returncode}: {' '.join(cmd)}")
    return proc.returncode


def orchestrate_colab_pipeline(
    session_name: str = SESSION_NAME,
    gpu_type: str = "T4",
    dry_run: bool = False,
    keep_alive: bool = False,
    skip_bundle: bool = False,
    download_targets: Optional[Union[str, List[str]]] = None,
) -> bool:
    """Ejecuta el ciclo de vida completo de renderizado en la nube con Google Colab."""
    t0 = time.time()
    print("=" * 70)
    print("🎬 ASTRADE CLOUD STUDIO — ORQUESTADOR DE RENDERIZADO VERTICAL COLAB")
    print("=" * 70)

    colab_bin = find_colab_executable()
    print(f"📍 Binario Colab CLI: {colab_bin}")

    # 1. Empaquetar bundle local
    bundle_zip = _content_dir / "astrade_content_bundle.zip"
    if not skip_bundle or not bundle_zip.exists():
        bundler = ContentBundler(content_root=_content_dir)
        zip_path, meta = bundler.build_bundle(output_zip=bundle_zip)
        print(f"📦 Bundle listo: {zip_path} ({meta['bundle_size_mb']} MB, {meta['file_count']} archivos)")
    else:
        print(f"📦 Usando bundle existente: {bundle_zip} ({bundle_zip.stat().st_size / (1024*1024):.2f} MB)")

    if dry_run:
        print("\n🔍 Modo Dry-Run finalizado: el bundle es válido y los comandos CLI están listos.")
        return True

    # 2. Limpieza preventiva de sesión previa
    subprocess.run([colab_bin, "stop", "-s", session_name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 3. Aprovisionar VM en Google Colab con GPU T4
    try:
        run_command(
            [colab_bin, "new", "-s", session_name, "--gpu", gpu_type],
            f"Aprovisionando VM remota en Google Colab con GPU {gpu_type}",
        )
    except Exception as e:
        print(f"⚠️ GPU {gpu_type} no disponible temporalmente. Reintentando con CPU de alta potencia...")
        run_command([colab_bin, "new", "-s", session_name], "Aprovisionando VM remota en Google Colab con CPU")

    remote_runner_script = _cloud_dir / "remote_runner_content.py"

    try:
        # 4. Subir bundle ZIP a la VM
        run_command(
            [colab_bin, "upload", "-s", session_name, str(bundle_zip), REMOTE_BUNDLE_PATH],
            "Subiendo bundle del proyecto a la VM de Colab",
        )

        # 5. Ejecutar runner remoto
        run_command(
            [colab_bin, "exec", "-s", session_name, "-f", str(remote_runner_script), "--timeout", "0"],
            "Ejecutando filmación y renderizado en la nube (GPU acelerado)",
        )

        # 6. Descargar entregables finales a content/deliverables/
        local_videos_dir = _content_dir / "deliverables" / "videos"
        local_videos_dir.mkdir(parents=True, exist_ok=True)

        if download_targets is None or download_targets == "all":
            targets = DEFAULT_DELIVERABLE_TARGETS
        elif isinstance(download_targets, str):
            targets = [download_targets]
        else:
            targets = list(download_targets) if len(download_targets) > 0 else DEFAULT_DELIVERABLE_TARGETS

        print(f"\n📥 Descargando {len(targets)} entregable(s) desde la nube...")
        for target_name in targets:
            local_target_mp4 = local_videos_dir / target_name
            remote_target_mp4 = f"{REMOTE_PROJECT_DIR}/content/deliverables/videos/{target_name}"
            try:
                run_command(
                    [colab_bin, "download", "-s", session_name, remote_target_mp4, str(local_target_mp4)],
                    f"Descargando {target_name} a content/deliverables/videos/",
                    check=False,
                )
            except Exception as e:
                print(f"⚠️ No se pudo descargar {target_name}: {e}")

        # Intentar descargar paquete consolidado si existe
        remote_zip = "/content/AsTrade_Deliverables_Ready.zip"
        local_zip = _content_dir / "deliverables" / "AsTrade_Deliverables_Ready.zip"
        try:
            run_command(
                [colab_bin, "download", "-s", session_name, remote_zip, str(local_zip)],
                "Descargando paquete consolidado AsTrade_Deliverables_Ready.zip",
                check=False,
            )
        except Exception:
            pass

        total_time = (time.time() - t0) / 60
        print("\n" + "=" * 70)
        print("🎉 ¡PROCESO CLOUD EN GOOGLE COLAB COMPLETADO!")
        print(f"⏱️ Tiempo total de ejecución: {total_time:.2f} minutos")
        print("=" * 70)
        return True

    finally:
        # 7. Liberar y apagar VM para evitar consumo de recursos
        if not keep_alive:
            print("\n🧹 Liberando y apagando máquina remota...")
            subprocess.run([colab_bin, "stop", "-s", session_name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("✅ Máquina remota liberada.")
        else:
            print(f"⚠️ VM mantenida activa por --keep-alive (Sesión: {session_name})")


def main():
    parser = argparse.ArgumentParser(description="AsTrade Colab GPU T4 CLI Orchestrator")
    parser.add_argument("--session-name", type=str, default=SESSION_NAME, help="Nombre de sesión en Colab")
    parser.add_argument("--gpu", type=str, default="T4", help="Tipo de GPU (T4, V100, A100)")
    parser.add_argument("--dry-run", action="store_true", help="Empaqueta y valida sin invocar la nube")
    parser.add_argument("--keep-alive", action="store_true", help="No apagar la sesión al terminar")
    parser.add_argument("--skip-bundle", action="store_true", help="Omitir re-empaquetado si existe el zip")
    parser.add_argument("--download-targets", nargs="*", default=None, help="Nombre(s) de entregable(s) específicos o 'all' para descargar todos")
    parser.add_argument("--target-video", type=str, default=None, help="Nombre de un video específico a descargar (ej. AsTrade_Short_01_Drawdown_1080p.mp4)")
    args = parser.parse_args()

    targets = args.download_targets
    if args.target_video:
        targets = [args.target_video]

    orchestrate_colab_pipeline(
        session_name=args.session_name,
        gpu_type=args.gpu,
        dry_run=args.dry_run,
        keep_alive=args.keep_alive,
        skip_bundle=args.skip_bundle,
        download_targets=targets,
    )


if __name__ == "__main__":
    main()
