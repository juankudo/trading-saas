"""
Tier 1 Opaque-Box E2E Tests: Area A (Deliverables & Pipeline) & Area B (R1 Messaging & Hook).
Tests T1-DELIV-01..06 and T1-MSG-01..06 (12 tests).
"""

from __future__ import annotations

import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tests.e2e_short_mvt import validators as val


def _target_langs() -> list[str]:
    lang = os.environ.get("E2E_SHORT_LANG", "all").strip().lower()
    if lang in ("es", "en"):
        return [lang]
    return ["es", "en"]


class TestT1Deliverables(unittest.TestCase):
    """Tier 1 Area A: Bilingual Deliverables & Pipeline Integration (T1-DELIV-01..06)."""

    def test_t1_deliv_01_live_es_en_mp4_deliverables_exist(self) -> None:
        """T1-DELIV-01: ES and EN final 9:16 MP4 deliverables exist and exceed 500 KB."""
        video_map = {"es": val.VIDEO_ES_PATH, "en": val.VIDEO_EN_PATH}
        for lang in _target_langs():
            vpath = val.require_file(video_map[lang], f"{lang.upper()} final Short MP4")
            size = vpath.stat().st_size
            self.assertGreater(
                size,
                500_000,
                f"[INVALID_MEDIA] {vpath.name} too small ({size} bytes <= 500,000).",
            )

    def test_t1_deliv_02_exact_9_16_60fps_h264_aac_stream_specs(self) -> None:
        """T1-DELIV-02: Both MP4s are 1080x1920, ~60fps, h264 yuv420p + aac >= 44.1kHz."""
        video_map = {"es": val.VIDEO_ES_PATH, "en": val.VIDEO_EN_PATH}
        for lang in _target_langs():
            info = val.probe_media(video_map[lang])
            v = info["video"]
            a = info["audio"]
            self.assertIsNotNone(v, f"[INVALID_MEDIA] Missing video stream in {video_map[lang]}")
            self.assertIsNotNone(a, f"[INVALID_MEDIA] Missing audio stream in {video_map[lang]}")
            self.assertEqual(v.get("codec_name"), "h264")
            self.assertEqual(int(v.get("width", 0)), 1080)
            self.assertEqual(int(v.get("height", 0)), 1920)
            self.assertEqual(v.get("pix_fmt"), "yuv420p")
            self.assertGreaterEqual(info["fps"], 59.0)
            self.assertLessEqual(info["fps"], 61.0)
            self.assertEqual(a.get("codec_name"), "aac")
            self.assertGreaterEqual(int(a.get("sample_rate", 0)), 44100)

    def test_t1_deliv_03_bilingual_independence_and_language_parity(self) -> None:
        """T1-DELIV-03: ES & EN have distinct audio tracks, localized copy, and matching structure."""
        manifest = val.load_manifest()
        self.assertIn("es", manifest)
        self.assertIn("en", manifest)

        es_block = manifest["es"]
        en_block = manifest["en"]
        self.assertNotEqual(
            str(es_block.get("audio_file", "")),
            str(en_block.get("audio_file", "")),
            "ES and EN must use independent audio files.",
        )

        es_text = " ".join(str(s.get("display_text", "")) for s in es_block.get("scenes", []))
        en_text = " ".join(str(s.get("display_text", "")) for s in en_block.get("scenes", []))
        self.assertTrue(es_text.strip() and en_text.strip())

        es_tokens = set(re.findall(r"\w+", es_text.lower()))
        en_tokens = set(re.findall(r"\w+", en_text.lower()))
        overlap_ratio = len(es_tokens & en_tokens) / max(1, len(es_tokens | en_tokens))
        self.assertLess(
            overlap_ratio,
            0.45,
            f"ES and EN copy overlap ratio too high ({overlap_ratio:.2f}); must be localized.",
        )

        self.assertRegex(es_text.lower(), r"d[ií]as\s+gratis|prueba\s+gratis")
        self.assertRegex(en_text.lower(), r"free\s+trial|days?\s+free")

    def test_t1_deliv_04_manifest_to_mp4_duration_sync(self) -> None:
        """T1-DELIV-04: MP4 duration aligns with manifest duration_sec (+/- 1.5s) and is < 60s."""
        manifest = val.load_manifest()
        video_map = {"es": val.VIDEO_ES_PATH, "en": val.VIDEO_EN_PATH}
        for lang in _target_langs():
            block = manifest[lang]
            m_dur = float(block.get("duration_sec", 0.0))
            scenes = block.get("scenes", [])
            self.assertTrue(scenes, f"Manifest {lang} has empty scenes.")
            last_end = float(scenes[-1].get("end_sec", 0.0))
            self.assertGreater(m_dur, 18.0)
            self.assertLessEqual(abs(m_dur - last_end), 1.5)

            info = val.probe_media(video_map[lang])
            mp4_dur = float(info["duration"])
            self.assertGreaterEqual(mp4_dur, 20.0)
            self.assertLessEqual(mp4_dur, 59.0)
            self.assertLessEqual(
                abs(mp4_dur - m_dur),
                1.5,
                f"{lang.upper()} MP4 duration ({mp4_dur:.2f}s) diverges from manifest ({m_dur:.2f}s).",
            )

    def test_t1_deliv_05_changelog_updated_and_no_autonomous_git_push(self) -> None:
        """T1-DELIV-05: CHANGELOG.md documents the Short MVT release and scripts never call git push."""
        val.require_file(val.CHANGELOG_PATH, "CHANGELOG.md")
        changelog = val.CHANGELOG_PATH.read_text(encoding="utf-8", errors="replace")
        # Validate the MVT section in CHANGELOG.md
        mvt_part = changelog.split("## [v3.9.26]")[0] if "## [v3.9.26]" in changelog else changelog[:2000]
        val.validate_white_label(mvt_part, "CHANGELOG.md (MVT section)")
        self.assertRegex(
            changelog,
            re.compile(r"market\s*vs\.?\s*trader|short_market_vs_trader|AsTrade_Short_MarketVsTrader", re.IGNORECASE),
            "CHANGELOG.md does not document the Market VS Trader bilingual Short.",
        )

        for script_path in (
            val.AUDIO_GENERATOR_SCRIPT,
            val.UI_CAPTURE_SCRIPT,
            val.RENDER_SCRIPT,
            val.PACKAGER_SCRIPT,
            val.REMOTE_RUNNER_SCRIPT,
            val.COLAB_RUNNER_SCRIPT,
            val.AUDIT_SCRIPT,
        ):
            val.require_file(script_path, script_path.name)
            txt = script_path.read_text(encoding="utf-8", errors="replace")
            self.assertNotRegex(
                txt,
                re.compile(r"\bgit\s+push\b", re.IGNORECASE),
                f"Prohibited 'git push' found in {script_path}",
            )

    def test_t1_deliv_06_html_stage_standalone_language_switch(self) -> None:
        """T1-DELIV-06: short_market_vs_trader.html?lang=es|en exposes getShortMetadata() & 7 scenes."""
        val.require_file(val.TEMPLATE_HTML_PATH, "HTML stage template")
        for lang in _target_langs():
            res = val.audit_html_dom_playwright(
                val.TEMPLATE_HTML_PATH,
                lang=lang,
                timestamps=[0.0],
                expect_hook_at_zero=True,
            )
            meta = res["metadata"]
            self.assertEqual(str(meta.get("lang", "")).lower(), lang)
            self.assertEqual(int(meta.get("sceneCount", 0)), 7)
            self.assertGreater(float(meta.get("durationSec", 0.0)), 20.0)
            self.assertEqual(meta.get("activeSceneId"), "hook_beatdown")


class TestT1Messaging(unittest.TestCase):
    """Tier 1 Area B: R1 Creative Concept, Frame 0 Hook & AsTrade Pillars (T1-MSG-01..06)."""

    def test_t1_msg_01_all_seven_contract_scene_ids_present(self) -> None:
        """T1-MSG-01: Manifest and HTML stage step through all 7 canonical scene IDs in order."""
        manifest = val.load_manifest()
        val.require_file(val.TEMPLATE_HTML_PATH, "HTML stage template")
        for lang in _target_langs():
            scenes = manifest[lang].get("scenes", [])
            ids = [s.get("id") for s in scenes]
            self.assertEqual(
                ids,
                val.CANONICAL_SCENE_IDS,
                f"{lang.upper()} scene IDs mismatch contract: {ids}",
            )
            mids = [
                round((float(s["start_sec"]) + float(s["end_sec"])) / 2.0, 3)
                for s in scenes
            ]
            res = val.audit_html_dom_playwright(
                val.TEMPLATE_HTML_PATH,
                lang=lang,
                timestamps=mids,
                expect_hook_at_zero=False,
            )
            observed_ids = [smp["metadata"].get("activeSceneId") for smp in res["samples"]]
            self.assertEqual(
                observed_ids,
                val.CANONICAL_SCENE_IDS,
                f"Playwright seekTime() activeSceneId mismatch for {lang}: {observed_ids}",
            )

    def test_t1_msg_02_frame_zero_hook_market_vs_trader_and_new_account(self) -> None:
        """T1-MSG-02: Frame 0 shows non-black Market VS Trader boxing hook & NEW ACCOUNT cycle."""
        manifest = val.load_manifest()
        val.require_file(val.TEMPLATE_HTML_PATH, "HTML stage template")
        video_map = {"es": val.VIDEO_ES_PATH, "en": val.VIDEO_EN_PATH}

        with tempfile.TemporaryDirectory() as tmp:
            for lang in _target_langs():
                hook_scene = manifest[lang]["scenes"][0]
                self.assertEqual(hook_scene.get("id"), "hook_beatdown")

                res = val.audit_html_dom_playwright(
                    val.TEMPLATE_HTML_PATH,
                    lang=lang,
                    timestamps=[0.0, min(2.0, float(hook_scene["end_sec"]) * 0.6)],
                    expect_hook_at_zero=True,
                )
                all_hook_txt = " ".join(
                    " ".join(s["visibleTexts"]) for s in res["samples"]
                ) + " " + str(hook_scene.get("display_text", ""))
                self.assertRegex(all_hook_txt, re.compile(r"market", re.IGNORECASE))
                self.assertRegex(all_hook_txt, re.compile(r"trader", re.IGNORECASE))
                self.assertRegex(all_hook_txt, re.compile(r"new\s+account", re.IGNORECASE))

                frame0 = Path(tmp) / f"frame0_{lang}.png"
                val.extract_frame(video_map[lang], 0.0, frame0)
                stats = val.analyze_frame_pixels(frame0)
                self.assertEqual((stats["width"], stats["height"]), (1080, 1920))
                self.assertGreater(stats["mean_lum"], 15.0)
                self.assertLess(stats["mean_lum"], 175.0)

    def test_t1_msg_03_pillar_drawdown_and_calculator_copy(self) -> None:
        """T1-MSG-03: Pillar 1 & 2 cover Drawdown/Prop Firm rules and Lot Calculator Pro (<2s)."""
        manifest = val.load_manifest()
        val.require_file(val.TEMPLATE_HTML_PATH, "HTML stage template")
        for lang in _target_langs():
            by_id = {s["id"]: s for s in manifest[lang]["scenes"]}
            dd_sc = by_id["pillar_drawdown"]
            calc_sc = by_id["pillar_calculator"]
            dd_mid = (float(dd_sc["start_sec"]) + float(dd_sc["end_sec"])) / 2.0
            calc_mid = (float(calc_sc["start_sec"]) + float(calc_sc["end_sec"])) / 2.0

            res = val.audit_html_dom_playwright(
                val.TEMPLATE_HTML_PATH,
                lang=lang,
                timestamps=[dd_mid, calc_mid],
                expect_hook_at_zero=False,
            )
            dd_dom = " ".join(res["samples"][0]["visibleTexts"]) + " " + str(dd_sc["display_text"])
            calc_dom = " ".join(res["samples"][1]["visibleTexts"]) + " " + str(calc_sc["display_text"])

            self.assertRegex(dd_dom, re.compile(r"drawdown", re.IGNORECASE))
            self.assertRegex(dd_dom, re.compile(r"fondeo|prop\s*firm|evaluaci[oó]n|evaluation", re.IGNORECASE))
            self.assertRegex(calc_dom, re.compile(r"lotaje|lot\s*size|lot", re.IGNORECASE))
            self.assertRegex(calc_dom, re.compile(r"<\s*2\s*s|2\s*seg|2\s*sec", re.IGNORECASE))

    def test_t1_msg_04_pillar_journal_and_backtesting_copy(self) -> None:
        """T1-MSG-04: Pillar 3 & 4 cover Win Rate/Profit Factor/Equity Curve and Backtesting + Profit Split/Payout."""
        manifest = val.load_manifest()
        val.require_file(val.TEMPLATE_HTML_PATH, "HTML stage template")
        for lang in _target_langs():
            by_id = {s["id"]: s for s in manifest[lang]["scenes"]}
            j_sc = by_id["pillar_journal"]
            b_sc = by_id["pillar_backtesting"]
            j_mid = (float(j_sc["start_sec"]) + float(j_sc["end_sec"])) / 2.0
            b_mid = (float(b_sc["start_sec"]) + float(b_sc["end_sec"])) / 2.0

            res = val.audit_html_dom_playwright(
                val.TEMPLATE_HTML_PATH,
                lang=lang,
                timestamps=[j_mid, b_mid],
                expect_hook_at_zero=False,
            )
            j_dom = " ".join(res["samples"][0]["visibleTexts"]) + " " + str(j_sc["display_text"])
            b_dom = " ".join(res["samples"][1]["visibleTexts"]) + " " + str(b_sc["display_text"])

            self.assertRegex(j_dom, re.compile(r"win\s*rate|efectividad", re.IGNORECASE))
            self.assertRegex(j_dom, re.compile(r"profit\s*factor", re.IGNORECASE))
            self.assertRegex(j_dom, re.compile(r"equidad|equity", re.IGNORECASE))

            self.assertRegex(b_dom, re.compile(r"back\s*-?testing", re.IGNORECASE))
            self.assertRegex(b_dom, re.compile(r"profit\s*split|payout", re.IGNORECASE))
            self.assertNotRegex(
                b_dom,
                re.compile(r"reproducci[oó]n\s+autom[aá]tica\s+de\s+velas|automatic\s+historical\s+candle\s+replay", re.IGNORECASE),
            )

    def test_t1_msg_05_knockout_cta_offer_and_url(self) -> None:
        """T1-MSG-05: Knockout CTA displays 7-day free trial ($0 today), 20% OFF, and astradehub.com."""
        manifest = val.load_manifest()
        val.require_file(val.TEMPLATE_HTML_PATH, "HTML stage template")
        for lang in _target_langs():
            cta_sc = {s["id"]: s for s in manifest[lang]["scenes"]}["knockout_cta"]
            cta_mid = (float(cta_sc["start_sec"]) + float(cta_sc["end_sec"])) / 2.0
            res = val.audit_html_dom_playwright(
                val.TEMPLATE_HTML_PATH,
                lang=lang,
                timestamps=[cta_mid],
                expect_hook_at_zero=False,
            )
            cta_dom = " ".join(res["samples"][0]["visibleTexts"]) + " " + str(cta_sc["display_text"])
            if lang == "es":
                self.assertRegex(cta_dom, re.compile(r"7\s*d[ií]as\s+gratis", re.IGNORECASE))
            else:
                self.assertRegex(cta_dom, re.compile(r"7[\s-]*days?\s*free(\s+trial)?", re.IGNORECASE))
            self.assertRegex(cta_dom, re.compile(r"20\s*%\s*off", re.IGNORECASE))
            self.assertIn("astradehub.com", cta_dom.lower())

    def test_t1_msg_06_three_act_narrative_progression_and_pacing(self) -> None:
        """T1-MSG-06: Scenes start at 0.0s, progress continuously without overlaps/gaps, and close on CTA."""
        manifest = val.load_manifest()
        for lang in _target_langs():
            scenes = manifest[lang]["scenes"]
            self.assertAlmostEqual(float(scenes[0]["start_sec"]), 0.0, delta=0.05)
            self.assertLessEqual(float(scenes[0]["end_sec"]), 6.0)
            self.assertEqual(scenes[-1]["id"], "knockout_cta")
            for idx in range(len(scenes) - 1):
                cur_end = float(scenes[idx]["end_sec"])
                nxt_start = float(scenes[idx + 1]["start_sec"])
                self.assertGreater(cur_end, float(scenes[idx]["start_sec"]))
                self.assertLessEqual(abs(nxt_start - cur_end), 0.15)


if __name__ == "__main__":
    unittest.main()
