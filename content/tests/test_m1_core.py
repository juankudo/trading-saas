"""Suite de pruebas unitarias y de integración para Milestone 1.

Verifica:
1. Normalización fonética dual (siglas en español y términos en inglés).
2. Integridad de los archivos de configuración (calendar.json y theme.json).
3. Generación de guiones en 3 actos, copys de redes y carruseles.
4. Síntesis neural con Edge-TTS y extracción de marcas temporales por palabra.
"""

import json
import os
import sys
import unittest
from pathlib import Path

# Añadir directorio content a sys.path
TEST_DIR = Path(__file__).resolve().parent
CONTENT_DIR = TEST_DIR.parent
if str(CONTENT_DIR) not in sys.path:
    sys.path.insert(0, str(CONTENT_DIR))

from engine.phonetics import to_phonetic_spanish
from engine.script_generator import ScriptGenerator, ScriptPackage
from engine.audio_engine import AudioEngine, AudioResult


class TestPhonetics(unittest.TestCase):
    """Pruebas del motor fonético español / inglés para trading."""

    def test_operational_acronyms(self):
        self.assertIn("Té Pé", to_phonetic_spanish("Toca tu TP"))
        self.assertIn("Full Té Pé", to_phonetic_spanish("Alcanzó Full TP"))
        self.assertIn("Ese Ele", to_phonetic_spanish("Protege tu SL"))
        self.assertIn("Bé E", to_phonetic_spanish("Mover a BE"))
        self.assertIn("riesgo beneficio", to_phonetic_spanish("Ratio 1:3 RR"))
        self.assertIn("Pé y Ele", to_phonetic_spanish("Revisa tu PnL"))

    def test_english_trading_terms(self):
        self.assertIn("dróudaun", to_phonetic_spanish("Cuidado con el Drawdown"))
        self.assertIn("tréiling dróudaun", to_phonetic_spanish("Evita el Trailing Drawdown"))
        self.assertIn("téik prófit", to_phonetic_spanish("Coloca el Take Profit"))
        self.assertIn("stóp los", to_phonetic_spanish("Ajusta tu Stop Loss"))
        self.assertIn("bréik íven", to_phonetic_spanish("Pasa la orden a Break Even"))
        self.assertIn("tréiding yérnal", to_phonetic_spanish("Abre tu Trading Journal"))
        self.assertIn("prófit fáktor", to_phonetic_spanish("Calcula tu Profit Factor"))
        self.assertIn("win reit", to_phonetic_spanish("No te fijes solo en el Win Rate"))

    def test_branding_and_urls(self):
        self.assertIn("As-Treid", to_phonetic_spanish("Bienvenido a AsTrade"))
        self.assertIn("as treid jab punto com", to_phonetic_spanish("Entra a astradehub.com"))

    def test_numbers_ratios_and_pairs(self):
        self.assertIn("uno a tres", to_phonetic_spanish("Ratio 1:3"))
        self.assertIn("Euro Dólar", to_phonetic_spanish("Operación en EURUSD"))
        self.assertIn("cien mil dólares", to_phonetic_spanish("Cuenta de $100,000"))
        self.assertIn("uno por ciento", to_phonetic_spanish("Riesgo de 1%"))

    def test_percentages_regression(self):
        """Regresión: porcentajes de uno o más dígitos y decimales sin corrupción de prefijo."""
        res_15 = to_phonetic_spanish("15%")
        self.assertNotIn("1cinco", res_15)
        self.assertIn("quince por ciento", res_15)

        res_25 = to_phonetic_spanish("25%")
        self.assertNotIn("2cinco", res_25)
        self.assertIn("veinticinco por ciento", res_25)

        res_05 = to_phonetic_spanish("0.5%")
        self.assertNotIn("0.cinco", res_05)
        self.assertIn("cero coma cinco por ciento", res_05)

        res_15_dec = to_phonetic_spanish("1.5%")
        self.assertNotIn("1.cinco", res_15_dec)
        self.assertIn("uno coma cinco por ciento", res_15_dec)

        res_11 = to_phonetic_spanish("11%")
        self.assertNotIn("1uno", res_11)
        self.assertIn("once por ciento", res_11)

        res_1 = to_phonetic_spanish("1%")
        self.assertIn("uno por ciento", res_1)

        res_5 = to_phonetic_spanish("5%")
        self.assertIn("cinco por ciento", res_5)

    def test_case_insensitive_acronyms_and_boundaries(self):
        """Regresión: siglas operativas en minúsculas y mayúsculas sin alterar palabras en español."""
        lower_sample = "mueve a tp y asegura tu sl pasando a be con buen rr y revisa tu pnl"
        phonetic = to_phonetic_spanish(lower_sample)
        self.assertIn("Té Pé", phonetic)
        self.assertIn("Ese Ele", phonetic)
        self.assertIn("Bé E", phonetic)
        self.assertIn("riesgo beneficio", phonetic)
        self.assertIn("Pé y Ele", phonetic)

        # Verificar que palabras regulares en español con 'be' no se corrompan
        spanish_words = "debe beber en su beneficio para que todo cabe y sube"
        preserved = to_phonetic_spanish(spanish_words)
        self.assertEqual(preserved, "debe beber en su beneficio para que todo cabe y sube")
        self.assertNotIn("Bé E", preserved)


class TestConfigurations(unittest.TestCase):
    """Pruebas de integridad de los archivos de configuración."""

    def setUp(self):
        self.config_dir = CONTENT_DIR / "config"
        self.calendar_path = self.config_dir / "calendar.json"
        self.theme_path = self.config_dir / "theme.json"

    def test_calendar_integrity(self):
        self.assertTrue(self.calendar_path.exists(), "calendar.json must exist")
        with open(self.calendar_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.assertIn("pillars", data)
        pillars = data["pillars"]
        self.assertEqual(len(pillars), 7, "Must contain exactly 7 daily pillars")

        # Verificar pilares del 1 al 7
        days = [p["day"] for p in pillars]
        self.assertEqual(days, list(range(1, 8)))

        # Verificar política de marca blanca (cero marcas comerciales en los pilares)
        pillars_str = json.dumps(pillars).lower()
        blacklisted = ["ftmo", "fundednext", "myforexfunds", "thefundedtrader", "topstep"]
        for brand in blacklisted:
            self.assertNotIn(brand, pillars_str, f"Blacklisted brand '{brand}' found in calendar.json pillars")

    def test_theme_integrity(self):
        self.assertTrue(self.theme_path.exists(), "theme.json must exist")
        with open(self.theme_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.assertIn("colors", data)
        colors = data["colors"]
        self.assertEqual(colors["background_base"], "#0b0f19")
        self.assertEqual(colors["accent_emerald"], "#10b981")
        self.assertEqual(colors["accent_cyan"], "#06b6d4")
        self.assertEqual(colors["accent_rose"], "#f43f5e")
        self.assertEqual(colors["accent_amber"], "#f59e0b")

        self.assertTrue(data.get("zero_blur_standards", {}).get("enforce_zero_blur", False))
        self.assertEqual(data.get("branding", {}).get("url"), "astradehub.com")


class TestScriptGenerator(unittest.TestCase):
    """Pruebas del generador de guiones y copys."""

    def setUp(self):
        self.generator = ScriptGenerator()

    def test_generate_all_pillars(self):
        for day in range(1, 8):
            pkg = self.generator.generate_for_day(day)
            self.assertIsInstance(pkg, ScriptPackage)
            self.assertEqual(pkg.day, day)
            self.assertTrue(len(pkg.hook) > 10)
            self.assertEqual(len(pkg.body_acts), 3)
            self.assertTrue(len(pkg.phonetic_narration_text) > 20)
            self.assertEqual(len(pkg.carousel_slides), 5)
            self.assertTrue("astradehub.com" in pkg.cta or "astradehub.com" in pkg.narration_text)

    def test_white_label_enforcement(self):
        custom = self.generator.generate_custom_topic("Estrategia para FTMO y FundedNext")
        lower_md = custom.to_markdown().lower()
        self.assertNotIn("ftmo", lower_md)
        self.assertNotIn("fundednext", lower_md)

    def test_white_label_all_fields_and_spaced_brands(self):
        """Regresión: marcas con espacios y sanitización en TODOS los campos del ScriptPackage."""
        spaced_topic = "Desafío con The Funded Trader, Funded Next, Top Step y My Forex Funds"
        pkg = self.generator.generate_custom_topic(spaced_topic)

        prohibited_substrings = [
            "the funded trader", "thefundedtrader",
            "funded next", "fundednext",
            "top step", "topstep",
            "my forex funds", "myforexfunds",
            "ftmo",
        ]

        def assert_clean(val: str, field_name: str):
            val_lower = val.lower()
            for bad in prohibited_substrings:
                self.assertNotIn(bad, val_lower, f"Prohibited brand '{bad}' leaked into {field_name}: '{val}'")

        assert_clean(pkg.title, "pkg.title")
        assert_clean(pkg.hook, "pkg.hook")
        assert_clean(pkg.solution, "pkg.solution")
        assert_clean(pkg.cta, "pkg.cta")
        assert_clean(pkg.narration_text, "pkg.narration_text")
        assert_clean(pkg.social_copy.caption, "pkg.social_copy.caption")

        for i, act in enumerate(pkg.body_acts):
            assert_clean(act.text, f"pkg.body_acts[{i}].text")
            assert_clean(act.visual_cue, f"pkg.body_acts[{i}].visual_cue")

        for i, slide in enumerate(pkg.carousel_slides):
            assert_clean(slide.title, f"pkg.carousel_slides[{i}].title")
            assert_clean(slide.body, f"pkg.carousel_slides[{i}].body")
            assert_clean(slide.kicker, f"pkg.carousel_slides[{i}].kicker")
            assert_clean(slide.highlight, f"pkg.carousel_slides[{i}].highlight")

    def test_long_custom_topic_slug(self):
        """Regresión: clamp de slug a max 40 caracteres y prevención de error MAX_PATH."""
        long_prompt = "Estrategia avanzada de liquidez institucional con confirmación en temporalidades menores para scalping en Forex y Cripto " * 5
        pkg = self.generator.generate_custom_topic(long_prompt)

        self.assertLessEqual(len(pkg.id), 40, f"Package ID '{pkg.id}' exceeds 40 characters")

        temp_dir = CONTENT_DIR / "tests" / "temp_slug_test"
        saved = self.generator.save_package(pkg, temp_dir)
        self.assertTrue(saved["json"].exists())
        self.assertTrue(saved["markdown"].exists())

        # Cleanup
        os.remove(saved["json"])
        os.remove(saved["markdown"])
        if temp_dir.exists():
            try:
                os.rmdir(temp_dir)
            except OSError:
                pass

    def test_save_package(self):
        output_dir = CONTENT_DIR / "tests" / "temp_output"
        pkg = self.generator.generate_for_day(2)
        saved = self.generator.save_package(pkg, output_dir)

        self.assertTrue(saved["json"].exists())
        self.assertTrue(saved["markdown"].exists())

        with open(saved["json"], "r", encoding="utf-8") as f:
            data = json.load(f)
            self.assertEqual(data["id"], pkg.id)

        # Cleanup
        os.remove(saved["json"])
        os.remove(saved["markdown"])
        if output_dir.exists():
            try:
                os.rmdir(output_dir)
            except OSError:
                pass


class TestAudioEngine(unittest.TestCase):
    """Pruebas del motor de síntesis de audio y extracción de subtítulos."""

    def setUp(self):
        self.engine = AudioEngine()
        self.test_output_dir = CONTENT_DIR / "tests" / "temp_audio"

    def test_voice_fallbacks_and_empty_validation(self):
        """Regresión: validación temprana de textos vacíos/puntuación y fallback secundario válido."""
        # 1. Verificar que SECONDARY_FALLBACK es es-ES-AlvaroNeural (voz oficial masculina España)
        self.assertEqual(
            AudioEngine.SECONDARY_FALLBACK,
            "es-ES-AlvaroNeural",
            "SECONDARY_FALLBACK must be es-ES-AlvaroNeural",
        )

        # 2. Validación temprana de texto vacío / espacios / solo puntuación
        invalid_texts = ["", "   ", "\n\t", ".... ??? !!!", "--- ... ,,,"]
        for bad_text in invalid_texts:
            with self.assertRaises(ValueError, msg=f"Should raise ValueError for '{bad_text}'"):
                self.engine.synthesize(
                    text=bad_text,
                    output_name="test_invalid",
                    output_dir=self.test_output_dir,
                )

    def test_synthesize_with_word_boundaries(self):
        phrase = "En AsTrade gestionas tu riesgo con rigor."
        result = self.engine.synthesize(
            text=phrase,
            output_name="test_m1_sample",
            output_dir=self.test_output_dir,
            apply_phonetics=True,
        )

        self.assertIsInstance(result, AudioResult)
        self.assertTrue(result.audio_path.exists())
        self.assertGreater(os.path.getsize(result.audio_path), 5000, "Audio MP3 must be non-empty")

        self.assertTrue(result.srt_path.exists())
        self.assertGreater(os.path.getsize(result.srt_path), 50, "SRT file must contain subtitles")

        self.assertTrue(result.cues_path.exists())
        self.assertGreater(len(result.word_cues), 3, "Must have extracted multiple word cues")

        # Validar orden cronológico de las marcas temporales
        prev_end = 0
        for cue in result.word_cues:
            self.assertGreaterEqual(cue.start_ms, prev_end - 100)  # Tolerancia ligera de solapamiento
            self.assertGreaterEqual(cue.end_ms, cue.start_ms)
            prev_end = cue.start_ms

        # Cleanup
        if result.audio_path.exists():
            os.remove(result.audio_path)
        if result.srt_path.exists():
            os.remove(result.srt_path)
        if result.cues_path.exists():
            os.remove(result.cues_path)
        if self.test_output_dir.exists():
            try:
                os.rmdir(self.test_output_dir)
            except OSError:
                pass


if __name__ == "__main__":
    unittest.main(verbosity=2)
