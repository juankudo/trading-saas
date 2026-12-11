"""Pruebas unitarias y de integración para Milestone 3:
CLI unificado de generación, lote inicial de entregables y documentación.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

# Rutas del proyecto
_tests_dir = Path(__file__).resolve().parent
_content_dir = _tests_dir.parent
if str(_content_dir) not in sys.path:
    sys.path.insert(0, str(_content_dir))
if str(_content_dir.parent) not in sys.path:
    sys.path.insert(0, str(_content_dir.parent))

from engine.poster_generator import VerticalPosterGenerator
from engine.script_generator import ScriptGenerator
from generate_daily_content import (
    find_ffmpeg_executable,
    mux_vertical_video_fast,
    produce_initial_batch,
    produce_single_package,
)


class TestMilestone3CLIDeliverables(unittest.TestCase):
    """Suite de validación de CLI unificado, entregables y documentación."""

    @classmethod
    def setUpClass(cls):
        cls.content_dir = _content_dir
        cls.deliverables_dir = _content_dir / "deliverables"
        cls.videos_dir = cls.deliverables_dir / "videos"
        cls.carousels_dir = cls.deliverables_dir / "carousels"
        cls.copies_dir = cls.deliverables_dir / "copies"

    def test_01_documentation_presence_and_structure(self):
        """Verifica que README.md y USAGE.md existan y contengan todas las secciones requeridas."""
        readme_path = self.content_dir / "README.md"
        usage_path = self.content_dir / "USAGE.md"

        self.assertTrue(readme_path.exists(), "content/README.md debe existir")
        self.assertTrue(usage_path.exists(), "content/USAGE.md debe existir")

        readme_text = readme_path.read_text(encoding="utf-8")
        self.assertIn("Arquitectura Desacoplada", readme_text)
        self.assertIn("Google Colab GPU T4", readme_text)
        self.assertIn("Zero-Blur", readme_text)
        self.assertIn("astradehub.com", readme_text)
        self.assertIn("Psicología & Disciplina", readme_text)
        self.assertIn("Gestión de Riesgo & Drawdown", readme_text)

        usage_text = usage_path.read_text(encoding="utf-8")
        self.assertIn("--batch-initial", usage_text)
        self.assertIn("--topic", usage_text)
        self.assertIn("--day", usage_text)
        self.assertIn("--mode colab", usage_text)
        self.assertIn("TikTok", usage_text)
        self.assertIn("Instagram", usage_text)

    def test_02_cli_help_option(self):
        """Verifica que el comando CLI --help responda exitosamente con todos los argumentos."""
        cli_path = self.content_dir / "generate_daily_content.py"
        cmd = [sys.executable, str(cli_path), "--help"]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        self.assertEqual(res.returncode, 0, f"CLI --help falló: {res.stderr}")
        self.assertIn("--topic", res.stdout)
        self.assertIn("--day", res.stdout)
        self.assertIn("--voice", res.stdout)
        self.assertIn("--mode", res.stdout)
        self.assertIn("--batch-initial", res.stdout)
        self.assertIn("--output-dir", res.stdout)

    def test_03_produce_single_package_day(self):
        """Verifica la generación de un paquete individual para un día específico."""
        with tempfile.TemporaryDirectory() as tmpdir:
            temp_out = Path(tmpdir)
            script_gen = ScriptGenerator()
            pkg = script_gen.generate_for_day(day=2)

            res = produce_single_package(
                package=pkg,
                output_dir=temp_out,
                voice="es-MX-JorgeNeural",
                skip_audio=True,
                skip_video=True,
                dry_run=False,
            )

            self.assertEqual(res["day"], 2)
            self.assertTrue(Path(res["copies"]["markdown"]).exists())
            self.assertTrue(Path(res["copies"]["metadata"]).exists())
            self.assertEqual(len(res["carousels_4_5"]), 5)
            self.assertEqual(len(res["carousels_1_1"]), 5)

            # Validar dimensiones de carruseles generados
            with Image.open(res["carousels_4_5"][0]) as slide_4_5:
                self.assertEqual(slide_4_5.size, (1080, 1350))
            with Image.open(res["carousels_1_1"][0]) as slide_1_1:
                self.assertEqual(slide_1_1.size, (1080, 1080))

    def test_04_produce_single_package_custom_topic(self):
        """Verifica la generación para un tema personalizado."""
        with tempfile.TemporaryDirectory() as tmpdir:
            temp_out = Path(tmpdir)
            script_gen = ScriptGenerator()
            pkg = script_gen.generate_custom_topic("Fair Value Gaps y Confluencias")

            res = produce_single_package(
                package=pkg,
                output_dir=temp_out,
                skip_audio=True,
                skip_video=True,
                dry_run=False,
            )

            md_content = Path(res["copies"]["markdown"]).read_text(encoding="utf-8")
            self.assertIn("Fair Value Gaps", md_content)
            self.assertIn("astradehub.com", md_content)

    def test_05_initial_batch_deliverables_presence(self):
        """Verifica la presencia y validez de todos los entregables del lote inicial."""
        # 1. Videos Verticales 9:16 (1080x1920)
        expected_videos = [
            "AsTrade_Short_01_Drawdown_1080p.mp4",
            "AsTrade_Short_02_Ratio_1080p.mp4",
            "AsTrade_Short_03_Journal_1080p.mp4",
        ]
        for v in expected_videos:
            vpath = self.videos_dir / v
            self.assertTrue(vpath.exists(), f"El video {v} debe existir en deliverables/videos/")
            self.assertGreater(vpath.stat().st_size, 50_000, f"El video {v} no debe estar vacío")

        # 2. Carruseles (carpetas y láminas 4:5 y 1:1)
        expected_carousels = [
            "content_01_drawdown",
            "content_02_ratio",
            "content_03_journal",
        ]
        for cname in expected_carousels:
            cdir = self.carousels_dir / cname
            self.assertTrue(cdir.exists(), f"El directorio de carrusel {cname} debe existir")
            for idx in range(1, 6):
                slide_4_5 = cdir / f"slide_{idx:02d}_4_5.png"
                slide_1_1 = cdir / f"slide_{idx:02d}_1_1.png"
                self.assertTrue(slide_4_5.exists(), f"Falta {slide_4_5}")
                self.assertTrue(slide_1_1.exists(), f"Falta {slide_1_1}")

                with Image.open(slide_4_5) as img_4_5:
                    self.assertEqual(img_4_5.size, (1080, 1350))
                with Image.open(slide_1_1) as img_1_1:
                    self.assertEqual(img_1_1.size, (1080, 1080))

        # 3. Copys y Metadatos en Markdown y JSON
        expected_copies = [
            ("content_01_drawdown_copy.md", "content_01_drawdown_metadata.json"),
            ("content_02_ratio_copy.md", "content_02_ratio_metadata.json"),
            ("content_03_journal_copy.md", "content_03_journal_metadata.json"),
        ]
        for md_name, json_name in expected_copies:
            md_path = self.copies_dir / md_name
            json_path = self.copies_dir / json_name
            self.assertTrue(md_path.exists(), f"Falta {md_name}")
            self.assertTrue(json_path.exists(), f"Falta {json_name}")

            # Validar contenido de Markdown
            md_text = md_path.read_text(encoding="utf-8")
            self.assertIn("astradehub.com", md_text)
            self.assertIn("#", md_text)  # Hashtags presentes

            # Validar contenido de JSON
            with open(json_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            self.assertIn("id", meta)
            self.assertIn("title", meta)
            self.assertIn("hook", meta)
            self.assertIn("cta", meta)
            self.assertIn("deliverables", meta)

    def test_06_white_label_compliance_in_copies(self):
        """Verifica el cumplimiento estricto de la política de marca blanca en los copys."""
        prohibited = [
            "FTMO", "The Funded Trader", "Topstep", "Funded Next",
            "My Forex Funds", "Funding Pips", "E8 Funding"
        ]
        copy_files = list(self.copies_dir.glob("*.md")) + list(self.copies_dir.glob("*.json"))
        self.assertGreater(len(copy_files), 0)

        for cf in copy_files:
            text = cf.read_text(encoding="utf-8")
            for brand in prohibited:
                self.assertNotIn(
                    brand.lower(),
                    text.lower(),
                    f"Violación de marca blanca detectada: '{brand}' en {cf.name}"
                )

    def test_07_poster_generator_dimensions(self):
        """Verifica que el generador de posters 9:16 produzca exactamente 1080x1920."""
        gen = VerticalPosterGenerator()
        poster = gen.render_poster(
            title="Prueba de Resolución 9:16",
            hook="Hook de prueba para validación de dimensiones",
            pillar="Gestión de Riesgo",
            content_id="test_poster",
        )
        self.assertEqual(poster.size, (1080, 1920))

    def test_08_ffmpeg_fast_muxing(self):
        """Verifica que la función de muxing rápido cree un MP4 reproducible."""
        with tempfile.TemporaryDirectory() as tmpdir:
            temp_path = Path(tmpdir)
            poster_img = Image.new("RGB", (1080, 1920), (11, 15, 25))
            poster_file = temp_path / "poster.png"
            poster_img.save(poster_file)

            out_mp4 = temp_path / "fast_video.mp4"
            mux_vertical_video_fast(
                poster_path=poster_file,
                audio_path=None,
                output_mp4_path=out_mp4,
                duration=1.0,
            )

            self.assertTrue(out_mp4.exists())
            self.assertGreater(out_mp4.stat().st_size, 5_000)


if __name__ == "__main__":
    unittest.main()
