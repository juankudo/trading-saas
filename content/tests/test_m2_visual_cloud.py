"""Suite de pruebas unitarias y de integración para Milestone 2.

Cubre:
1. Generador de carruseles estáticos (Pillow): dimensiones 4:5 y 1:1, headers PNG, contenido de láminas y fuentes.
2. Empaquetador liviano de Colab (bundler): tamaño estricto < 10 MB, integridad de hashes SHA-256 y manifiesto.
3. Plantilla vertical 9:16 HTML5/GSAP: estándar Zero-Blur, estructura DOM 1080x1920, branding AsTrade y sistema de subtítulos por palabra.
4. Runner remoto y orquestador CLI: sintaxis, importabilidad, detección de entorno y argumentos.
5. Cuaderno Jupyter de Colab: formato nbformat v4, integridad de JSON y celdas operativas.
"""

import inspect
import json
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from PIL import Image

# Añadir directorio content a sys.path
TESTS_DIR = Path(__file__).resolve().parent
CONTENT_DIR = TESTS_DIR.parent
if str(CONTENT_DIR) not in sys.path:
    sys.path.insert(0, str(CONTENT_DIR))

from engine.carousel_generator import CarouselGenerator, FontManager, wrap_text, DIMENSIONS
from engine.script_generator import ScriptGenerator
from cloud.bundler import ContentBundler, MAX_BUNDLE_BYTES
import cloud.remote_runner_content as remote_runner
import cloud.run_colab_content as colab_orchestrator


class TestCarouselGenerator(unittest.TestCase):
    """Pruebas del motor de renderizado de carruseles estáticos zero-blur."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.generator = CarouselGenerator(output_dir=self.temp_dir.name)
        self.script_gen = ScriptGenerator()
        self.sample_package = self.script_gen.generate_package(day=2)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_carousel_dimensions_4_5(self):
        """Verifica que las láminas en 4:5 tengan dimensiones exactas de 1080x1350."""
        paths = self.generator.generate_carousel(self.sample_package, content_id="test_4_5", aspect_ratio="4:5")
        self.assertGreaterEqual(len(paths), 5)

        for p in paths:
            self.assertTrue(p.exists(), f"El archivo {p} no existe")
            self.assertGreater(p.stat().st_size, 10000, f"Lámina {p} sospechosamente vacía")
            with Image.open(p) as img:
                self.assertEqual(img.size, (1080, 1350))
                self.assertEqual(img.format, "PNG")

    def test_carousel_dimensions_1_1(self):
        """Verifica que las láminas en 1:1 tengan dimensiones exactas de 1080x1080."""
        paths = self.generator.generate_carousel(self.sample_package, content_id="test_1_1", aspect_ratio="1:1")
        self.assertGreaterEqual(len(paths), 5)

        for p in paths:
            self.assertTrue(p.exists())
            self.assertGreater(p.stat().st_size, 10000)
            with Image.open(p) as img:
                self.assertEqual(img.size, (1080, 1080))
                self.assertEqual(img.format, "PNG")

    def test_slide_content_and_text_wrapping(self):
        """Verifica que el algoritmo de división de texto (wrap_text) respete el ancho especificado."""
        font = FontManager.get_font("bold", 32)
        sample_text = "¿Por qué el 90% de los traders pierden su prueba de fondeo por este único error de cálculo?"
        lines = wrap_text(sample_text, font, max_width=500)
        self.assertGreater(len(lines), 1)
        for line in lines:
            bbox = font.getbbox(line)
            w = bbox[2] - bbox[0]
            self.assertLessEqual(w, 500)

    def test_all_five_slide_types_rendering(self):
        """Verifica que cada uno de los 5 tipos de slides (Hook, Trap, Math, Solution, CTA) renderice sin errores."""
        default_slides = self.generator._get_default_slides()
        self.assertEqual(len(default_slides), 5)
        for idx, slide_info in enumerate(default_slides, start=1):
            img_4_5 = self.generator.render_slide(slide_info, idx, total_slides=5, aspect_ratio="4:5")
            self.assertIsInstance(img_4_5, Image.Image)
            self.assertEqual(img_4_5.size, (1080, 1350))

            img_1_1 = self.generator.render_slide(slide_info, idx, total_slides=5, aspect_ratio="1:1")
            self.assertIsInstance(img_1_1, Image.Image)
            self.assertEqual(img_1_1.size, (1080, 1080))

    def test_slide_rendering_safe_with_none_values(self):
        """Verifica que valores explícitos None en slide_data no causen AttributeError."""
        font = FontManager.get_font("bold", 24)
        self.assertEqual(wrap_text(None, font, 500), [])

        slide_none = {"title": None, "body": None, "highlight": None, "kicker": None}
        for idx in range(1, 6):
            img = self.generator.render_slide(slide_none, idx, total_slides=5, aspect_ratio="4:5")
            self.assertIsInstance(img, Image.Image)


class TestContentBundler(unittest.TestCase):
    """Pruebas del empaquetador de despliegue ultraligero para Colab."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.output_zip = Path(self.temp_dir.name) / "test_bundle.zip"
        self.bundler = ContentBundler(content_root=CONTENT_DIR)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_bundle_creation_and_size_limit(self):
        """Verifica que el ZIP se genere correctamente y su peso sea estrictamente < 10 MB."""
        zip_path, meta = self.bundler.build_bundle(output_zip=self.output_zip)
        self.assertTrue(zip_path.exists())
        size_bytes = zip_path.stat().st_size

        # Verificación estricta de infraestructura: < 10 MB
        self.assertLess(size_bytes, MAX_BUNDLE_BYTES, f"El bundle pesa {size_bytes} bytes, superando 10 MB")
        self.assertGreater(size_bytes, 100000, "El bundle es sospechosamente liviano (< 100 KB)")

        # Verificar manifest metadata
        self.assertEqual(meta["max_allowed_bundle_bytes"], MAX_BUNDLE_BYTES)
        self.assertIn("files", meta)
        self.assertGreater(meta["file_count"], 15)

    def test_bundle_contents_integrity(self):
        """Verifica que todos los archivos requeridos para la filmación en Colab estén en el ZIP."""
        zip_path, _ = self.bundler.build_bundle(output_zip=self.output_zip)
        with zipfile.ZipFile(zip_path, "r") as zf:
            file_names = set(zf.namelist())

            # 1. Manifiesto
            self.assertIn("package_manifest.json", file_names)
            self.assertIn("content/package_manifest.json", file_names)

            # 2. Template HTML5 9:16
            self.assertIn("content/templates/video_template_9_16.html", file_names)

            # 3. Assets de marca, música y configuraciones
            self.assertTrue(any("assets/brand" in fn for fn in file_names))
            self.assertTrue(any("assets/music" in fn for fn in file_names))
            self.assertIn("content/config/calendar.json", file_names)
            self.assertIn("content/config/theme.json", file_names)

            # 4. Scripts ejecutables
            self.assertIn("content/cloud/remote_runner_content.py", file_names)
            self.assertIn("content/engine/carousel_generator.py", file_names)

            # 5. Comprobar que no se incluyan videos pesados ya renderizados
            for fn in file_names:
                self.assertFalse(fn.endswith(".mp4") and "deliverables/videos" in fn, f"Video pesado filtrado al bundle: {fn}")
                self.assertFalse("__pycache__" in fn, f"Cache de Python en el bundle: {fn}")

    def test_bundler_build_bundle_signature_inspection(self):
        """Verifica que inspect.signature(ContentBundler.build_bundle) no falle con NameError por Union."""
        sig = inspect.signature(ContentBundler.build_bundle)
        self.assertIn("output_zip", sig.parameters)
        self.assertIn("force", sig.parameters)


class TestVideoTemplateHTML(unittest.TestCase):
    """Pruebas del canvas vertical 9:16 en HTML5 + Tailwind + GSAP."""

    def setUp(self):
        self.template_path = CONTENT_DIR / "templates" / "video_template_9_16.html"
        self.assertTrue(self.template_path.exists(), "video_template_9_16.html no encontrado")
        self.html_content = self.template_path.read_text(encoding="utf-8")

    def test_zero_blur_standard_compliance(self):
        """Cumplimiento estricto: CERO desenfoque (NO backdrop-filter: blur ni filter: blur)."""
        self.assertNotIn("backdrop-filter: blur", self.html_content, "Violación de regla: backdrop-filter blur detectado")
        self.assertNotIn("backdrop-filter:blur", self.html_content)
        self.assertNotIn("filter: blur", self.html_content, "Violación de regla: filter blur detectado")
        self.assertNotIn("filter:blur", self.html_content)

    def test_viewport_and_dimensions(self):
        """Verifica que el canvas esté configurado para resolución vertical nítida 1080x1920."""
        self.assertIn("width=1080", self.html_content)
        self.assertIn("height=1920", self.html_content)
        self.assertIn("1080px", self.html_content)
        self.assertIn("1920px", self.html_content)

    def test_required_libraries_and_branding(self):
        """Verifica la inclusión de Tailwind, GSAP, FontAwesome y elementos de marca AsTrade."""
        self.assertIn("tailwindcss", self.html_content)
        self.assertIn("gsap", self.html_content)
        self.assertIn("font-awesome", self.html_content)
        self.assertIn("AsTrade", self.html_content)
        self.assertIn("astradehub.com", self.html_content)

    def test_core_astrade_feature_cards_present(self):
        """Verifica que las 3 tarjetas de funcionalidades clave de AsTrade estén implementadas."""
        # Tarjeta 1: Drawdown & Stoplight
        self.assertIn("scene-drawdown", self.html_content)
        self.assertIn("Trailing", self.html_content)

        # Tarjeta 2: Equity Curve & Métricas
        self.assertIn("scene-metrics", self.html_content)
        self.assertIn("Profit Factor", self.html_content)
        self.assertIn("equityGrad", self.html_content)

        # Tarjeta 3: Bitácora en 30s & Antes/Después
        self.assertIn("scene-journal", self.html_content)
        self.assertIn("ANTES", self.html_content)
        self.assertIn("DESPUÉS", self.html_content)

    def test_synchronized_subtitles_system(self):
        """Verifica la presencia del contenedor de subtítulos karaoke dinámicos por palabra."""
        self.assertIn("karaoke-text", self.html_content)
        self.assertIn("word-token", self.html_content)
        self.assertIn("window.loadCues", self.html_content)
        self.assertIn("window.seekTo", self.html_content)


class TestColabScriptsAndNotebook(unittest.TestCase):
    """Pruebas de compilación, sintaxis y validez de scripts de Colab y Jupyter Notebook."""

    def test_remote_runner_module_exports(self):
        """Verifica que remote_runner_content.py tenga las funciones requeridas y compile."""
        self.assertTrue(callable(remote_runner.run_pipeline))
        self.assertTrue(callable(remote_runner.assemble_video_with_audio_ducking))
        self.assertTrue(callable(remote_runner.check_nvenc_available))
        self.assertTrue(callable(remote_runner.is_running_in_colab))

    def test_colab_orchestrator_module_exports(self):
        """Verifica que run_colab_content.py tenga las funciones requeridas y localice colab.exe."""
        self.assertTrue(callable(colab_orchestrator.orchestrate_colab_pipeline))
        self.assertTrue(callable(colab_orchestrator.find_colab_executable))
        colab_path = colab_orchestrator.find_colab_executable()
        self.assertTrue(isinstance(colab_path, str) and len(colab_path) > 0)

    def test_interactive_colab_notebook_structure(self):
        """Verifica que AsTrade_Content_Pipeline_Colab.ipynb sea un JSON válido conforme a nbformat v4."""
        nb_path = CONTENT_DIR / "AsTrade_Content_Pipeline_Colab.ipynb"
        self.assertTrue(nb_path.exists(), "El notebook AsTrade_Content_Pipeline_Colab.ipynb no existe")

        data = json.loads(nb_path.read_text(encoding="utf-8"))
        self.assertEqual(data.get("nbformat"), 4)
        self.assertIn("cells", data)
        self.assertGreaterEqual(len(data["cells"]), 6)

        # Verificar presencia de celdas críticas
        cell_sources = ["".join(c["source"]) for c in data["cells"]]
        full_text = "\n".join(cell_sources)

        self.assertIn("nvidia-smi", full_text, "Falta celda de verificación de GPU")
        self.assertIn("ffmpeg", full_text, "Falta celda de instalación de dependencias multimedia")
        self.assertIn("playwright", full_text, "Falta celda de instalación de Playwright")
        self.assertIn("remote_runner_content.py", full_text, "Falta celda de ejecución del runner")
        self.assertIn("astradehub.com", full_text, "Falta mención institucional a AsTrade")

    def test_remote_runner_60fps_and_build_master_video_alias(self):
        """Verifica que build_master_video sea exportado y que se configure 60 FPS."""
        self.assertTrue(callable(remote_runner.build_master_video))
        src_film = inspect.getsource(remote_runner.film_vertical_short_playwright)
        self.assertIn("record_video_fps", src_film)
        src_assemble = inspect.getsource(remote_runner.assemble_video_with_audio_ducking)
        self.assertIn('"-r", "60"', src_assemble)

    def test_colab_orchestrator_download_targets_parameter(self):
        """Verifica que orchestrate_colab_pipeline soporte download_targets personalizables."""
        sig = inspect.signature(colab_orchestrator.orchestrate_colab_pipeline)
        self.assertIn("download_targets", sig.parameters)
        res = colab_orchestrator.orchestrate_colab_pipeline(dry_run=True, download_targets=["test.mp4"])
        self.assertTrue(res)


if __name__ == "__main__":
    unittest.main()
