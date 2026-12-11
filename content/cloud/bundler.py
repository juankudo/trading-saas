"""Empaquetador de despliegue ultraligero para Google Colab GPU T4 — AsTrade Content Pipeline.

Empaqueta plantillas HTML5/GSAP, assets de marca, audios institucionales, configuraciones
y scripts de ejecución remota en un archivo ZIP de alta compresión estrictamente < 10 MB
(típicamente 2 a 4 MB), omitiendo videos generados, caches de Python y artefactos pesados.
"""

import hashlib
import json
import os
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple, Union

# Directorio base del subsistema content
_content_dir = Path(__file__).resolve().parent.parent
if str(_content_dir) not in sys.path:
    sys.path.insert(0, str(_content_dir))

DEFAULT_BUNDLE_NAME = "astrade_content_bundle.zip"
MAX_BUNDLE_BYTES = 10 * 1024 * 1024  # 10 MB Límite Estricto


class ContentBundler:
    """Empaquetador de artefactos para ejecución remota en Google Colab."""

    def __init__(self, content_root: Optional[Path] = None):
        self.content_root = Path(content_root) if content_root else _content_dir
        self.bundle_name = DEFAULT_BUNDLE_NAME

    def _should_exclude(self, rel_path: Path) -> bool:
        """Determina si un archivo o carpeta debe ser excluido del bundle."""
        parts = rel_path.parts
        # Excluir carpetas temporales, caches y VCS
        for p in parts:
            if p in ("__pycache__", ".git", ".pytest_cache", ".gemini", "node_modules"):
                return True
            if p.startswith("."):
                return True

        # Excluir videos pesados ya renderizados en deliverables
        if "deliverables" in parts and "videos" in parts and rel_path.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm"):
            return True

        # Excluir bundles zip anidados
        if rel_path.suffix.lower() == ".zip":
            return True

        # Excluir archivos compilados de python
        if rel_path.suffix.lower() in (".pyc", ".pyo"):
            return True

        return False

    def _collect_files(self) -> List[Tuple[Path, str]]:
        """Recopila los archivos necesarios para el bundle y sus rutas relativas de archivo."""
        collected: List[Tuple[Path, str]] = []

        # Carpetas requeridas en content/
        target_subdirs = [
            "templates",
            "assets/brand",
            "assets/charts",
            "assets/music",
            "config",
            "engine",
            "cloud",
            "deliverables/copies",
        ]

        for subdir in target_subdirs:
            target_path = self.content_root / subdir
            if not target_path.exists():
                continue
            for root, _, files in os.walk(target_path):
                for f in files:
                    full_p = Path(root) / f
                    rel_p = full_p.relative_to(self.content_root)
                    if not self._should_exclude(rel_p):
                        # En el zip, guardamos bajo prefijo content/ para replicar estructura
                        arc_name = f"content/{rel_p.as_posix()}"
                        collected.append((full_p, arc_name))

        # Añadir archivos clave en la raíz de content si existen
        root_candidates = [
            "AsTrade_Content_Pipeline_Colab.ipynb",
            "generate_daily_content.py",
            "README.md",
            "USAGE.md",
        ]
        for rc in root_candidates:
            full_rc = self.content_root / rc
            if full_rc.exists():
                arc_name = f"content/{rc}"
                collected.append((full_rc, arc_name))

        return collected

    def _calculate_sha256(self, file_path: Path) -> str:
        """Calcula el hash SHA-256 de un archivo para el manifiesto de integridad."""
        sha = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                sha.update(chunk)
        return sha.hexdigest()

    def create_manifest(self, file_entries: List[Tuple[Path, str]]) -> Dict[str, Any]:
        """Genera el manifiesto de metadatos e integridad del bundle."""
        manifest_files: List[Dict[str, Any]] = []
        total_uncompressed = 0

        for full_p, arc_name in file_entries:
            size = full_p.stat().st_size
            total_uncompressed += size
            manifest_files.append({
                "archive_path": arc_name,
                "size_bytes": size,
                "sha256": self._calculate_sha256(full_p),
            })

        return {
            "name": "AsTrade Content Pipeline Bundle",
            "version": "1.0.0",
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "target_environment": "Google Colab GPU T4 (Ubuntu Linux)",
            "file_count": len(manifest_files),
            "uncompressed_bytes": total_uncompressed,
            "max_allowed_bundle_bytes": MAX_BUNDLE_BYTES,
            "files": manifest_files,
            "instructions": {
                "unpack_command": "unzip -q astrade_content_bundle.zip -d /content/trading-saas",
                "execution_command": "python /content/trading-saas/content/cloud/remote_runner_content.py",
            }
        }

    def build_bundle(self, output_zip: Optional[Union[str, Path]] = None, force: bool = True) -> Tuple[Path, Dict[str, Any]]:
        """Empaqueta el bundle completo en un archivo ZIP con compresión DEFLATE.
        
        Valida que el archivo final sea menor a 10 MB.
        """
        if output_zip:
            zip_path = Path(output_zip)
        else:
            zip_path = self.content_root / self.bundle_name

        if zip_path.exists() and not force:
            raise FileExistsError(f"El bundle {zip_path} ya existe y force=False.")

        file_entries = self._collect_files()
        manifest_data = self.create_manifest(file_entries)
        manifest_json_str = json.dumps(manifest_data, indent=2, ensure_ascii=False)

        # Crear archivo ZIP con compresión máxima estándar
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            # 1. Añadir el manifiesto en la raíz del ZIP y dentro de content/
            zf.writestr("package_manifest.json", manifest_json_str)
            zf.writestr("content/package_manifest.json", manifest_json_str)

            # 2. Añadir todos los archivos seleccionados
            for full_p, arc_name in file_entries:
                zf.write(full_p, arcname=arc_name)

        final_size = zip_path.stat().st_size
        manifest_data["bundle_size_bytes"] = final_size
        manifest_data["bundle_size_mb"] = round(final_size / (1024 * 1024), 2)
        manifest_data["bundle_zip_path"] = str(zip_path)

        # Validación del límite de 10 MB
        if final_size > MAX_BUNDLE_BYTES:
            zip_path.unlink(missing_ok=True)
            raise ValueError(
                f"Límite de tamaño excedido: el bundle pesa {final_size / (1024*1024):.2f} MB, "
                f"pero el máximo estricto es de {MAX_BUNDLE_BYTES / (1024*1024):.1f} MB."
            )

        return zip_path, manifest_data


if __name__ == "__main__":
    bundler = ContentBundler()
    print("📦 Empaquetando bundle para Google Colab...")
    zip_out, meta = bundler.build_bundle()
    print(f"✅ ¡Bundle generado con éxito en: {zip_out}!")
    print(f"   * Tamaño: {meta['bundle_size_mb']} MB ({meta['bundle_size_bytes']} bytes)")
    print(f"   * Total de archivos: {meta['file_count']}")
    print(f"   * Límite máximo: {MAX_BUNDLE_BYTES / (1024*1024):.1f} MB (Cumplido: {meta['bundle_size_bytes'] < MAX_BUNDLE_BYTES})")
