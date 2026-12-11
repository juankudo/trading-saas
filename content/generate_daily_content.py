#!/usr/bin/env python3
"""CLI Unificado de Generación Diaria de Contenido para AsTrade.

Automatiza la producción continua de contenido promocional para TikTok e Instagram:
1. Generación de guiones en 3 actos y copys optimizados (MD / JSON).
2. Síntesis de locución neural con Edge-TTS (es-MX-JorgeNeural / DaliaNeural / ÁlvaroNeural).
3. Extracción de marcas temporales por palabra y subtítulos dinámicos (.srt y .cues.json).
4. Generación de carruseles de 5 láminas en 4:5 (1080x1350) y 1:1 (1080x1080) zero-blur con Pillow.
5. Ensamblaje liviano de video vertical 9:16 (1080x1920) sin sobrecargar CPU (fast muxing).
6. Desacoplamiento a Google Colab GPU T4 para filmación pesada con Playwright cuando se solicita (--mode colab).
"""

import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

# Asegurar directorios en sys.path
_content_dir = Path(__file__).resolve().parent
if str(_content_dir) not in sys.path:
    sys.path.insert(0, str(_content_dir))
if str(_content_dir.parent) not in sys.path:
    sys.path.insert(0, str(_content_dir.parent))

# Importaciones del motor local
from engine.audio_engine import AudioEngine, AudioResult
from engine.carousel_generator import CarouselGenerator
from engine.poster_generator import VerticalPosterGenerator
from engine.script_generator import ScriptGenerator, ScriptPackage


def find_ffmpeg_executable() -> str:
    """Detecta el binario de FFmpeg disponible en el entorno."""
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and os.path.exists(exe):
            return exe
    except Exception:
        pass

    which_path = shutil.which("ffmpeg") or shutil.which("ffmpeg.exe")
    if which_path and os.path.exists(which_path):
        return which_path

    candidates = [
        r"C:\Users\Juan\AppData\Local\Python\pythoncore-3.15-64\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe",
        r"C:\Users\Juan\AppData\Local\Programs\LNV\Stremio-4\ffmpeg.exe",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c

    return "ffmpeg"


def mux_vertical_video_fast(
    poster_path: Path,
    audio_path: Optional[Path],
    output_mp4_path: Path,
    duration: float = 15.0,
    fps: int = 30,
) -> Path:
    """Ensambla un video vertical 9:16 (1080x1920) de forma ultrarrápida (< 1s, 0% CPU).
    
    Combina el canvas poster y el audio en una sola pasada con codificación H.264 ultrafast,
    garantizando compatibilidad universal con TikTok e Instagram.
    """
    ffmpeg_exe = find_ffmpeg_executable()
    output_mp4_path.parent.mkdir(parents=True, exist_ok=True)

    if audio_path and audio_path.exists() and audio_path.stat().st_size > 0:
        cmd = [
            ffmpeg_exe,
            "-y",
            "-loop", "1",
            "-framerate", str(fps),
            "-i", str(poster_path),
            "-i", str(audio_path),
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-tune", "stillimage",
            "-c:a", "aac",
            "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            "-shortest",
            "-movflags", "+faststart",
            str(output_mp4_path),
        ]
    else:
        # Si no hay audio disponible, generar audio silencioso con duración exacta
        cmd = [
            ffmpeg_exe,
            "-y",
            "-loop", "1",
            "-framerate", str(fps),
            "-i", str(poster_path),
            "-f", "lavfi",
            "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-t", str(duration),
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-tune", "stillimage",
            "-c:a", "aac",
            "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            "-shortest",
            "-movflags", "+faststart",
            str(output_mp4_path),
        ]

    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg falló al generar el video vertical: {proc.stderr[-400:]}")

    return output_mp4_path


def produce_single_package(
    package: ScriptPackage,
    output_dir: Path,
    voice: str = "es-MX-JorgeNeural",
    video_filename: Optional[str] = None,
    copy_name_prefix: Optional[str] = None,
    carousel_folder_name: Optional[str] = None,
    skip_audio: bool = False,
    skip_video: bool = False,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Genera el paquete completo de contenido: copys, audio, carruseles y video 9:16."""
    output_dir = Path(output_dir)
    copies_dir = output_dir / "copies"
    carousels_dir = output_dir / "carousels"
    videos_dir = output_dir / "videos"

    copies_dir.mkdir(parents=True, exist_ok=True)
    carousels_dir.mkdir(parents=True, exist_ok=True)
    videos_dir.mkdir(parents=True, exist_ok=True)

    cid = package.id
    prefix = copy_name_prefix or cid
    c_folder = carousel_folder_name or cid
    v_name = video_filename or f"AsTrade_Short_{cid}_1080p.mp4"

    result: Dict[str, Any] = {
        "id": cid,
        "title": package.title,
        "pillar": package.pillar,
        "day": package.day,
        "theme_id": package.theme_id,
        "copies": {},
        "audio": None,
        "carousels_4_5": [],
        "carousels_1_1": [],
        "video": None,
    }

    print(f"\n📦 Produciendo paquete: [{cid}] {package.title}")

    # 1. Copys y Metadatos en Markdown y JSON
    copy_md_path = copies_dir / f"{prefix}_copy.md"
    meta_json_path = copies_dir / f"{prefix}_metadata.json"

    # Rutas heredadas para compatibilidad cruzada
    legacy_md_path = copies_dir / f"{prefix}_script.md"
    legacy_json_path = copies_dir / f"{prefix}_meta.json"

    md_content = package.to_markdown()
    meta_dict = package.to_dict()

    if not dry_run:
        with open(copy_md_path, "w", encoding="utf-8") as f:
            f.write(md_content)
        with open(legacy_md_path, "w", encoding="utf-8") as f:
            f.write(md_content)
        with open(meta_json_path, "w", encoding="utf-8") as f:
            json.dump(meta_dict, f, ensure_ascii=False, indent=2)
        with open(legacy_json_path, "w", encoding="utf-8") as f:
            json.dump(meta_dict, f, ensure_ascii=False, indent=2)

    result["copies"]["markdown"] = str(copy_md_path)
    result["copies"]["metadata"] = str(meta_json_path)
    print(f"  📝 Copys listos: {copy_md_path.name} y {meta_json_path.name}")

    # 2. Síntesis de Audio Neural y Subtítulos
    audio_path = None
    srt_path = None
    cues_path = None
    audio_duration = 20.0

    if not skip_audio and not dry_run:
        print(f"  🎙️ Sintetizando locución neural con voz '{voice}'...")
        try:
            audio_engine = AudioEngine(voice=voice)
            audio_res = audio_engine.synthesize(
                text=package.phonetic_narration_text or package.narration_text,
                output_name=f"{prefix}_audio",
                output_dir=copies_dir,
                apply_phonetics=False,  # Ya viene preprocesado en el ScriptPackage
            )
            audio_path = audio_res.audio_path
            srt_path = audio_res.srt_path
            cues_path = audio_res.cues_path
            audio_duration = audio_res.duration_seconds
            result["audio"] = {
                "audio_path": str(audio_path),
                "srt_path": str(srt_path),
                "cues_path": str(cues_path),
                "duration_seconds": audio_duration,
                "voice": audio_res.voice_used,
            }
            print(f"     * Audio generado: {audio_path.name} ({audio_duration:.1f}s)")
        except Exception as e:
            print(f"     ⚠️ Advertencia en síntesis de audio: {e}")
    else:
        print("  ℹ️ Síntesis de audio omitida (--skip-audio / --dry-run)")

    # 3. Carruseles de 5 Láminas (4:5 y 1:1)
    if not dry_run:
        print(f"  🎨 Renderizando carruseles de 5 láminas en 4:5 y 1:1...")
        carousel_gen = CarouselGenerator(output_dir=carousels_dir)
        paths_4_5 = carousel_gen.generate_carousel(package, content_id=c_folder, aspect_ratio="4:5")
        paths_1_1 = carousel_gen.generate_carousel(package, content_id=c_folder, aspect_ratio="1:1")
        result["carousels_4_5"] = [str(p) for p in paths_4_5]
        result["carousels_1_1"] = [str(p) for p in paths_1_1]
        print(f"     * {len(paths_4_5)} láminas 4:5 en {c_folder}/")
        print(f"     * {len(paths_1_1)} láminas 1:1 en {c_folder}/")
    else:
        print("  ℹ️ Renderizado de carruseles simulado (--dry-run)")

    # 4. Poster Vertical 9:16 y Video MP4
    if not skip_video and not dry_run:
        print(f"  🎬 Renderizando poster y video vertical 9:16...")
        poster_gen = VerticalPosterGenerator()
        poster_img = poster_gen.render_poster(
            title=package.title,
            hook=package.hook,
            pillar=package.pillar,
            content_id=cid,
        )
        temp_poster_path = output_dir / f"temp_poster_{cid}.png"
        poster_img.save(temp_poster_path, "PNG")

        final_video_path = videos_dir / v_name
        try:
            mux_vertical_video_fast(
                poster_path=temp_poster_path,
                audio_path=audio_path,
                output_mp4_path=final_video_path,
                duration=audio_duration,
            )
            result["video"] = str(final_video_path)
            size_mb = final_video_path.stat().st_size / (1024 * 1024)
            print(f"     * Video MP4 vertical 9:16 listo: {final_video_path.name} ({size_mb:.2f} MB)")
        finally:
            if temp_poster_path.exists():
                temp_poster_path.unlink()
    else:
        print("  ℹ️ Video omitido (--skip-video / --dry-run)")

    # Actualizar metadatos JSON con los entregables finales
    if not dry_run and meta_json_path.exists():
        meta_dict["deliverables"] = {
            "video_path": result.get("video"),
            "copy_markdown": str(copy_md_path),
            "metadata_json": str(meta_json_path),
            "carousels_4_5": result.get("carousels_4_5", []),
            "carousels_1_1": result.get("carousels_1_1", []),
            "audio": result.get("audio"),
        }
        with open(meta_json_path, "w", encoding="utf-8") as f:
            json.dump(meta_dict, f, ensure_ascii=False, indent=2)
        with open(legacy_json_path, "w", encoding="utf-8") as f:
            json.dump(meta_dict, f, ensure_ascii=False, indent=2)

    return result


def produce_initial_batch(
    output_dir: Path,
    voice: str = "es-MX-JorgeNeural",
    mode: str = "local",
    skip_audio: bool = False,
    skip_video: bool = False,
    dry_run: bool = False,
) -> List[Dict[str, Any]]:
    """Produce el lote inicial completo de 3 entregables institucionales listos para publicar:
    
    1. Drawdown Trailing & Límite Diario (content_01_drawdown)
    2. Ratio Asimétrico 1:3 & Profit Factor (content_02_ratio)
    3. Bitácora Visual en 30s & Antes/Después (content_03_journal)
    """
    print("=" * 75)
    print("🚀 INICIANDO PRODUCCIÓN DEL LOTE INICIAL DE ENTREGABLES ASTRADE (3 PIEZAS)")
    print("=" * 75)

    script_gen = ScriptGenerator()
    results: List[Dict[str, Any]] = []

    # Configuración de los 3 entregables clave
    deliverable_configs = [
        {
            "day": 2,
            "id": "content_01_drawdown",
            "video_filename": "AsTrade_Short_01_Drawdown_1080p.mp4",
            "copy_name_prefix": "content_01_drawdown",
            "carousel_folder_name": "content_01_drawdown",
        },
        {
            "day": 3,
            "id": "content_02_ratio",
            "video_filename": "AsTrade_Short_02_Ratio_1080p.mp4",
            "copy_name_prefix": "content_02_ratio",
            "carousel_folder_name": "content_02_ratio",
        },
        {
            "day": 5,
            "id": "content_03_journal",
            "video_filename": "AsTrade_Short_03_Journal_1080p.mp4",
            "copy_name_prefix": "content_03_journal",
            "carousel_folder_name": "content_03_journal",
        },
    ]

    for cfg in deliverable_configs:
        pkg = script_gen.generate_for_day(cfg["day"])
        pkg.id = cfg["id"]  # Asegurar concordancia exacta con la convención de nombres
        res = produce_single_package(
            package=pkg,
            output_dir=output_dir,
            voice=voice,
            video_filename=cfg["video_filename"],
            copy_name_prefix=cfg["copy_name_prefix"],
            carousel_folder_name=cfg["carousel_folder_name"],
            skip_audio=skip_audio,
            skip_video=skip_video,
            dry_run=dry_run,
        )
        results.append(res)

    # Si se especificó modo colab, crear bundle y disparar orquestación
    if mode == "colab" and not dry_run:
        print("\n" + "=" * 75)
        print("☁️ MODO COLAB ACTIVADO: EMPAQUETANDO BUNDLE Y DISPARANDO ORQUESTADOR")
        print("=" * 75)
        try:
            from cloud.bundler import ContentBundler
            from cloud.run_colab_content import orchestrate_colab_pipeline

            bundler = ContentBundler(content_root=_content_dir)
            bundle_zip, _ = bundler.build_bundle()
            print(f"📦 Bundle listo: {bundle_zip}")

            orchestrate_colab_pipeline(dry_run=False)
        except Exception as e:
            print(f"⚠️ Nota de orquestación Colab: {e}")

    print("\n" + "=" * 75)
    print("✅ LOTE INICIAL DE ENTREGABLES FINALIZADO CON ÉXITO")
    print(f"   * Piezas generadas: {len(results)}")
    print(f"   * Directorio de entrega: {output_dir}")
    print("=" * 75)
    return results


def main():
    parser = argparse.ArgumentParser(
        description="AsTrade Daily Content Pipeline — CLI Unificado de Producción",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--topic",
        type=str,
        default=None,
        help="Tema personalizado para generación ad-hoc (ej. 'Order Blocks y Liquidez').",
    )
    parser.add_argument(
        "--day",
        type=int,
        default=None,
        choices=range(1, 8),
        help=(
            "Pilar del día en el calendario semanal (1 al 7):\n"
            "  1: Psicología & Disciplina\n"
            "  2: Gestión de Riesgo & Drawdown\n"
            "  3: Métricas Analíticas & R:R\n"
            "  4: Sesiones & Overtrading\n"
            "  5: Bitácora Visual & Registro Eficiente\n"
            "  6: Estudio de Caso / Breakdown 1:3\n"
            "  7: Planificación Semanal & Metas"
        ),
    )
    parser.add_argument(
        "--voice",
        type=str,
        default="es-MX-JorgeNeural",
        help="Voz neural para Edge-TTS (default: 'es-MX-JorgeNeural', 'es-MX-DaliaNeural', 'es-ES-AlvaroNeural').",
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="local",
        choices=["local", "colab"],
        help="Modo de ejecución: 'local' (rápido y liviano) o 'colab' (GPU T4 en la nube).",
    )
    parser.add_argument(
        "--batch-initial",
        action="store_true",
        help="Genera el lote inicial completo de 3 entregables clave (Drawdown, Ratio 1:3, Journaling).",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=str(_content_dir / "deliverables"),
        help="Directorio destino para guardar los entregables (default: 'content/deliverables').",
    )
    parser.add_argument(
        "--skip-audio",
        action="store_true",
        help="Omitir síntesis de audio neural (útil para pruebas rápidas sin conexión).",
    )
    parser.add_argument(
        "--skip-video",
        action="store_true",
        help="Omitir ensamblaje de video MP4.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulación de ejecución sin escribir archivos en disco.",
    )

    args = parser.parse_args()
    output_path = Path(args.output_dir)

    # 1. Si se solicita lote inicial
    if args.batch_initial:
        produce_initial_batch(
            output_dir=output_path,
            voice=args.voice,
            mode=args.mode,
            skip_audio=args.skip_audio,
            skip_video=args.skip_video,
            dry_run=args.dry_run,
        )
        return

    script_gen = ScriptGenerator()

    # 2. Si se solicita tema personalizado
    if args.topic:
        pkg = script_gen.generate_custom_topic(args.topic)
        produce_single_package(
            package=pkg,
            output_dir=output_path,
            voice=args.voice,
            skip_audio=args.skip_audio,
            skip_video=args.skip_video,
            dry_run=args.dry_run,
        )
        return

    # 3. Si se solicita día específico o día de hoy por defecto
    selected_day = args.day if args.day is not None else datetime.datetime.now().isoweekday()
    if selected_day > 7:
        selected_day = 1

    pkg = script_gen.generate_for_day(selected_day)
    produce_single_package(
        package=pkg,
        output_dir=output_path,
        voice=args.voice,
        skip_audio=args.skip_audio,
        skip_video=args.skip_video,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
