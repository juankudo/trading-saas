"""R2 Phonetics Normalizer, Pre-TTS Leak Validator, White-Label Guard & Manifest Validator.

Isolated module for the bilingual "Market VS Trader" 9:16 Short audio pipeline.
Does NOT touch production `content/engine/phonetics.py` or `scripts/audio/generate_promo_*.py`.

Run unit tests via:
    python -m unittest scripts.audio.short_mvt_phonetics -v
"""

from __future__ import annotations

from pathlib import Path
import re
import tempfile
import unittest
from typing import Any, Dict, List, Sequence, Tuple

REQUIRED_SCENE_IDS: Tuple[str, ...] = (
    "hook_beatdown",
    "bell_pivot",
    "pillar_drawdown",
    "pillar_calculator",
    "pillar_journal",
    "pillar_backtesting",
    "knockout_cta",
)

EXPECTED_VOICES: Dict[str, str] = {
    "es": "es-MX-JorgeNeural",
    "en": "en-US-ChristopherNeural",
}

MANDATORY_R2_TOKENS: Tuple[str, ...] = (
    "tréider",
    "tréiding",
    "dróudaun",
    "stóp-los",
    "téik-prófit",
    "bák-tésting",
    "prófit-split",
    "péiaut",
    "dáshbord",
)

# Letter boundaries aware of Spanish accented characters and ñ/ü
_B_L = r"(?<![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"
_B_R = r"(?![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"

PHONETIC_RULES_ES: List[Tuple[str, str]] = [
    # 1. Domain & Brand protection first (placeholders avoid trade/hub corruption)
    (r"(?i)(?:https?://)?astradehub\.com\b", "__BRAND_URL__"),
    (r"(?i)\bastradehub\s+punto\s+com\b", "__BRAND_URL__"),
    (r"(?i)\bAs\s+Trade\s+j[oó]b\s+punto\s+com\b", "__BRAND_URL__"),
    (r"(?i)\bAs[\s-]*Trade\b", "__BRAND_NAME__"),
    (r"(?i)\bAs[\s-]*Tr[eé]id\b", "__BRAND_NAME__"),
    # Preserve valid legacy As-Treid token if already present
    (r"\bAs-Treid\b", "__BRAND_TREID__"),

    # 2. Compound R2 Technical Terms (must precede single-word rules)
    (r"(?i)\bTrailing[\s-]+(?:Drawdown|DD)\b", "tréiling dróudaun"),
    (r"(?i)\bDaily[\s-]+(?:Drawdown|DD)\b", "déili dróudaun"),
    (r"(?i)\bMax(?:imum)?[\s-]+(?:Drawdown|DD)\b", "máx dróudaun"),
    (r"(?i)\bDrawdown\b", "dróudaun"),
    (r"(?i)\bStop[\s-]+Loss\b", "stóp-los"),
    (r"(?i)\bSt[oó]p\s+Los\b", "stóp-los"),
    (r"(?i)\bEst[oó]p[\s-]+Los\b", "stóp-los"),
    (r"(?i)\bTake[\s-]+Profit\b", "téik-prófit"),
    (r"(?i)\bT[eé]ik\s+Pr[oó]fit\b", "téik-prófit"),
    (r"(?i)\bBack[\s-]*testing\b", "bák-tésting"),
    (r"(?i)\bB[aá]k\s*t[eé]sting\b", "bák-tésting"),
    (r"(?i)\bProfit[\s-]+Split\b", "prófit-split"),
    (r"(?i)\bPr[oó]fit\s+Split\b", "prófit-split"),
    (r"(?i)\bProfit[\s-]+Factor\b", "prófit fáktor"),
    (r"(?i)\bWin[\s-]+Rate\b", "uín reit"),
    (r"(?i)\bBreak[\s-]+Even\b", "bréik-íven"),
    (r"(?i)\bEquity[\s-]+Curve\b", "curva de equidad"),
    (r"(?i)\bNew[\s-]+Account\b", "niú akáunt"),
    (r"(?i)\bProp[\s-]+Firms\b", "próp firms"),
    (r"(?i)\bProp[\s-]+Firm\b", "próp firm"),

    # 3. Single-word R2 Terms (plurals BEFORE singulars)
    (r"(?i)\bOvertrading\b", "óver-tréiding"),
    (r"(?i)\bTrading\b", "tréiding"),
    (r"(?i)\bTraders\b", "tréiders"),
    (r"(?i)\bTrader\b", "tréider"),
    (r"(?i)\bPayouts\b", "péiauts"),
    (r"(?i)\bPayout\b", "péiaut"),
    (r"(?i)\bDashboards\b", "dáshbords"),
    (r"(?i)\bDashboard\b", "dáshbord"),
    (r"(?i)\bSetups\b", "sétaps"),
    (r"(?i)\bSetup\b", "sétap"),
    (r"(?i)\bMarket\b", "mercado"),
    (r"(?i)\bTrades\b", "tréids"),
    (r"(?i)\bTrade\b", "tréid"),

    # 4. Acronyms, Promo & Currency Tokens
    (r"(?i)\bFull[\s-]+TP\b", "Full Té Pé"),
    (r"\bTP\b", "Té Pé"),
    (r"\bSL\b", "Ese Ele"),
    (r"\bBE\b", "Bé E"),
    (r"(?i)\bP[&n]L\b", "Pé y Ele"),
    (r"\bK\.?O\.?\b", "nocaut"),
    (r"\bOK\b", "kei óu"),
    (r"(?<!\d)20\s*%\s*OFF\b", "veinte por ciento de descuento"),
    (r"(\d+)\s*%\s*OFF\b", r"\1 por ciento de descuento"),
    (r"\bOFF\b", "de descuento"),
    (r"\$0\b", "cero dólares"),
]

FORBIDDEN_ES_PATTERNS: List[Tuple[str, str]] = [
    ("trader/traders", rf"{_B_L}traders?{_B_R}"),
    ("trading/overtrading", rf"{_B_L}(?:over)?trading{_B_R}"),
    ("drawdown", rf"{_B_L}drawdown{_B_R}"),
    ("stop loss (unadapted)", rf"{_B_L}stop[\s-]*loss?{_B_R}"),
    (
        "stóp los / estóp los (missing hyphen or wrong prefix)",
        rf"{_B_L}(?:st[oó]p\s+loss?|est[oó]p[\s-]*loss?){_B_R}",
    ),
    (
        "take profit / téik prófit (unadapted or missing hyphen)",
        rf"{_B_L}(?:take[\s-]*profit|t[eé]ik\s+pr[oó]fit){_B_R}",
    ),
    (
        "backtesting / baktésting (unadapted or missing hyphen)",
        rf"{_B_L}(?:back[\s-]*test(?:ing)?|b[aá]kt[eé]sting|b[aá]k\s+t[eé]sting){_B_R}",
    ),
    (
        "profit split / prófit split (unadapted or missing hyphen)",
        rf"{_B_L}(?:profit[\s-]*split|pr[oó]fit\s+split){_B_R}",
    ),
    ("payout/payouts", rf"{_B_L}payouts?{_B_R}"),
    ("dashboard/dashboards", rf"{_B_L}dashboards?{_B_R}"),
    ("As Tréid (forbidden brand pronunciation)", rf"{_B_L}as[\s-]*tréid{_B_R}"),
    ("AsTrade (unadapted brand)", rf"{_B_L}astrade{_B_R}"),
    ("astradehub.com (unadapted URL)", r"astradehub\.com"),
    ("win rate (unadapted)", rf"{_B_L}win[\s-]*rate{_B_R}"),
    ("profit factor (unadapted)", rf"{_B_L}profit[\s-]*factor{_B_R}"),
    ("setup/setups (unadapted)", rf"{_B_L}setups?{_B_R}"),
    ("prop firm/firms (unadapted)", rf"{_B_L}prop[\s-]*firms?{_B_R}"),
    ("daily/max dd (unadapted)", rf"{_B_L}(?:(?:daily|max)[\s-]+)?dd{_B_R}"),
    ("new account (unadapted)", rf"{_B_L}new[\s-]+account{_B_R}"),
    ("market (unadapted English)", rf"{_B_L}market{_B_R}"),
    ("OFF (unadapted English)", rf"{_B_L}off{_B_R}"),
    ("unadapted trade/trades (not As Trade)", rf"(?<!\bas\s){_B_L}trades?{_B_R}"),
]

BANNED_WHITE_LABEL_PATTERNS: List[Tuple[str, str]] = [
    ("FTMO", rf"{_B_L}ftmo{_B_R}"),
    ("FundedNext", r"funded\s*next"),
    ("MyForexFunds", r"my\s*forex\s*funds"),
    ("The Funded Trader", r"the\s*funded\s*trader"),
    ("Topstep", r"top\s*step"),
    ("Apex", rf"{_B_L}apex{_B_R}"),
    ("Funding Pips", r"funding\s*pips"),
    ("E8 Funding", r"e8\s*funding"),
]

# Tokens that must NEVER leak into clean orthographic display_text, cues, or .srt
PHONETIC_DISPLAY_LEAK_PATTERNS: List[Tuple[str, str]] = [
    ("tréider/tréiders", rf"{_B_L}tréiders?{_B_R}"),
    ("tréiding", rf"{_B_L}tréiding{_B_R}"),
    ("dróudaun", rf"{_B_L}dróudaun{_B_R}"),
    ("stóp-los", rf"{_B_L}(?:stóp[\s-]*los|stóp[\s-]+loss?|estóp[\s-]*los){_B_R}"),
    ("téik-prófit", rf"{_B_L}(?:téik[\s-]*pr[oó]fit|take[\s-]*prófit){_B_R}"),
    ("bák-tésting", rf"{_B_L}(?:bák[\s-]*t[eé]sting|back[\s-]*tésting){_B_R}"),
    ("prófit-split", rf"{_B_L}prófit[\s-]*split{_B_R}"),
    ("péiaut", rf"{_B_L}péiauts?{_B_R}"),
    ("dáshbord", rf"{_B_L}dáshbords?{_B_R}"),
    ("uín reit", rf"{_B_L}u[ií]n\s+reit{_B_R}"),
    ("prófit fáktor", rf"{_B_L}(?:prófit\s+factor|prófit\s+fáktor|profit\s+fáktor){_B_R}"),
    ("sétap/sétaps", rf"{_B_L}sétaps?{_B_R}"),
    ("jób", rf"{_B_L}jób{_B_R}"),
    ("As-Treid", rf"{_B_L}as[\s-]*treid{_B_R}"),
]


def to_phonetic_spanish_short(text: str) -> str:
    """Normalize Spanish+English copy into strict R2 phonetic Spanish for edge-tts."""
    if not text:
        return ""
    res = text
    for pat, rep in PHONETIC_RULES_ES:
        res = re.sub(pat, rep, res)
    res = res.replace("__BRAND_URL__", "As Trade jób punto com")
    res = res.replace("__BRAND_NAME__", "As Trade")
    res = res.replace("__BRAND_TREID__", "As-Treid")
    return re.sub(r"\s+", " ", res).strip()


def validate_white_label(text: str) -> None:
    """Raise ValueError if any banned third-party prop firm brand appears in text."""
    if not text:
        return
    violations: List[str] = []
    for label, pat in BANNED_WHITE_LABEL_PATTERNS:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            violations.append(f"{label} ({m.group(0)!r})")
    if violations:
        raise ValueError("White-label violation detected: " + "; ".join(violations))


def validate_es_tts_phonetics(text: str) -> None:
    """Pre-TTS guard: raise ValueError on any unadapted English term or banned brand."""
    if not text or not text.strip():
        raise ValueError("Empty TTS text is not allowed.")
    leaks: List[str] = []
    for label, pat in FORBIDDEN_ES_PATTERNS:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            leaks.append(f"{label}: {m.group(0)!r}")
    if leaks:
        raise ValueError("ES TTS phonetic leak detected: " + "; ".join(leaks))
    validate_white_label(text)


def validate_clean_display_text(text: str) -> None:
    """Raise ValueError if phonetic spellings leak into display_text, cues, or .srt."""
    if not text or not text.strip():
        raise ValueError("Empty display text is not allowed.")
    leaks: List[str] = []
    for label, pat in PHONETIC_DISPLAY_LEAK_PATTERNS:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            leaks.append(f"{label}: {m.group(0)!r}")
    if leaks:
        raise ValueError(
            "Phonetic token leaked into orthographic display/subtitle text: "
            + "; ".join(leaks)
        )
    validate_white_label(text)


def validate_manifest_schema(
    manifest: Dict[str, Any],
    base_dir: Path,
    min_duration_sec: float = 28.0,
    max_duration_sec: float = 38.0,
) -> None:
    """Validate manifest_short_mvt.json against PROJECT.md § Interface Contracts."""
    if not isinstance(manifest, dict):
        raise ValueError("Manifest must be a JSON object.")

    for lang in ("es", "en"):
        if lang not in manifest or not isinstance(manifest[lang], dict):
            raise ValueError(f"Manifest missing top-level language object '{lang}'.")

        block = manifest[lang]
        for req_key in ("voice", "audio_file", "duration_sec", "scenes", "sfx_events"):
            if req_key not in block:
                raise ValueError(f"[{lang}] Missing required key '{req_key}'.")

        if block["voice"] != EXPECTED_VOICES[lang]:
            raise ValueError(
                f"[{lang}] Expected voice {EXPECTED_VOICES[lang]!r}, got {block['voice']!r}."
            )

        audio_rel = block["audio_file"]
        if not isinstance(audio_rel, str) or not audio_rel.strip():
            raise ValueError(f"[{lang}] audio_file must be a non-empty relative path.")
        audio_path = base_dir / audio_rel
        if not audio_path.is_file() or audio_path.stat().st_size <= 0:
            raise ValueError(f"[{lang}] Missing or empty audio_file: {audio_path}")

        dur = block["duration_sec"]
        if not isinstance(dur, (int, float)) or dur <= 0:
            raise ValueError(f"[{lang}] Invalid duration_sec: {dur!r}")
        if not (min_duration_sec <= float(dur) <= max_duration_sec):
            raise ValueError(
                f"[{lang}] duration_sec={dur} out of bounds [{min_duration_sec}, {max_duration_sec}]."
            )

        scenes = block["scenes"]
        if not isinstance(scenes, list) or len(scenes) != len(REQUIRED_SCENE_IDS):
            raise ValueError(
                f"[{lang}] Expected {len(REQUIRED_SCENE_IDS)} scenes, got {len(scenes) if isinstance(scenes, list) else type(scenes)}."
            )

        actual_ids = tuple(s.get("id") for s in scenes if isinstance(s, dict))
        if actual_ids != REQUIRED_SCENE_IDS:
            raise ValueError(
                f"[{lang}] Scene IDs {actual_ids!r} do not match contract {REQUIRED_SCENE_IDS!r}."
            )

        if scenes[0].get("start_sec") != 0.0:
            raise ValueError(
                f"[{lang}] scenes[0].start_sec must be 0.0, got {scenes[0].get('start_sec')!r}."
            )

        es_all_tts_parts: List[str] = []

        for idx, scene in enumerate(scenes):
            for skey in (
                "id",
                "start_sec",
                "end_sec",
                "duration_sec",
                "display_text",
                "tts_input_text",
                "cues",
            ):
                if skey not in scene:
                    raise ValueError(f"[{lang}] Scene {idx} missing key '{skey}'.")

            s_start = float(scene["start_sec"])
            s_end = float(scene["end_sec"])
            s_dur = float(scene["duration_sec"])
            if s_start >= s_end or s_dur <= 0:
                raise ValueError(
                    f"[{lang}] Scene {scene['id']} invalid timing: {s_start}..{s_end} ({s_dur})."
                )
            if abs((s_end - s_start) - s_dur) > 0.002:
                raise ValueError(
                    f"[{lang}] Scene {scene['id']} duration_sec={s_dur} != end-start ({s_end - s_start:.4f})."
                )
            if idx < len(scenes) - 1:
                next_start = float(scenes[idx + 1]["start_sec"])
                if abs(s_end - next_start) > 0.001:
                    raise ValueError(
                        f"[{lang}] Non-contiguous boundary between {scene['id']} ({s_end}) and {scenes[idx + 1]['id']} ({next_start})."
                    )
            else:
                if abs(s_end - float(dur)) > 0.001:
                    raise ValueError(
                        f"[{lang}] Final scene end_sec={s_end} != duration_sec={dur}."
                    )

            display_text = scene["display_text"]
            tts_text = scene["tts_input_text"]
            validate_clean_display_text(display_text)
            validate_white_label(tts_text)
            if lang == "es":
                validate_es_tts_phonetics(tts_text)
                es_all_tts_parts.append(tts_text)

            cues = scene["cues"]
            if not isinstance(cues, list) or not cues:
                raise ValueError(f"[{lang}] Scene {scene['id']} must have non-empty cues.")

            scene_start_ms = round(s_start * 1000)
            scene_end_ms = round(s_end * 1000)
            prev_end_ms = scene_start_ms
            joined_words: List[str] = []

            for c_idx, cue in enumerate(cues):
                if not isinstance(cue, dict):
                    raise ValueError(f"[{lang}] Scene {scene['id']} cue {c_idx} not dict.")
                word = cue.get("word")
                c_start = cue.get("start_ms")
                c_end = cue.get("end_ms")
                if not isinstance(word, str) or not word.strip():
                    raise ValueError(f"[{lang}] Scene {scene['id']} cue {c_idx} empty word.")
                if not isinstance(c_start, int) or not isinstance(c_end, int):
                    raise ValueError(
                        f"[{lang}] Scene {scene['id']} cue {c_idx} timestamps must be int ms."
                    )
                if not (scene_start_ms <= c_start < c_end <= scene_end_ms):
                    raise ValueError(
                        f"[{lang}] Scene {scene['id']} cue {c_idx} ({c_start}..{c_end}) out of [{scene_start_ms}..{scene_end_ms}]."
                    )
                if c_start < prev_end_ms:
                    raise ValueError(
                        f"[{lang}] Scene {scene['id']} cue {c_idx} overlaps previous cue ({c_start} < {prev_end_ms})."
                    )
                prev_end_ms = c_end
                joined_words.append(word)

            joined_str = " ".join(joined_words)
            expected_str = " ".join(display_text.split())
            if joined_str != expected_str:
                raise ValueError(
                    f"[{lang}] Scene {scene['id']} cues do not reconstruct display_text: {joined_str!r} != {expected_str!r}"
                )
            validate_clean_display_text(joined_str)

        if lang == "es":
            combined_es = " ".join(es_all_tts_parts).lower()
            missing_r2 = [tok for tok in MANDATORY_R2_TOKENS if tok not in combined_es]
            if missing_r2:
                raise ValueError(
                    f"[es] Combined ES script missing mandatory R2 tokens: {missing_r2}"
                )

        sfx_events = block["sfx_events"]
        if not isinstance(sfx_events, list) or not sfx_events:
            raise ValueError(f"[{lang}] sfx_events must be a non-empty list.")

        for ev_idx, ev in enumerate(sfx_events):
            if not isinstance(ev, dict):
                raise ValueError(f"[{lang}] sfx_events[{ev_idx}] must be dict.")
            for ekey in ("id", "file", "at_sec", "gain_db", "scene_id"):
                if ekey not in ev:
                    raise ValueError(f"[{lang}] sfx_events[{ev_idx}] missing key '{ekey}'.")
            if ev["scene_id"] not in REQUIRED_SCENE_IDS:
                raise ValueError(
                    f"[{lang}] sfx_events[{ev_idx}] invalid scene_id {ev['scene_id']!r}."
                )
            at_sec = ev["at_sec"]
            if not isinstance(at_sec, (int, float)) or not (0.0 <= float(at_sec) <= float(dur)):
                raise ValueError(
                    f"[{lang}] sfx_events[{ev_idx}] at_sec={at_sec} out of [0, {dur}]."
                )
            if not isinstance(ev["gain_db"], (int, float)):
                raise ValueError(f"[{lang}] sfx_events[{ev_idx}] gain_db must be numeric.")
            sfx_path = base_dir / ev["file"]
            if not sfx_path.is_file() or sfx_path.stat().st_size <= 0:
                raise ValueError(f"[{lang}] Missing or empty SFX file: {sfx_path}")


class TestShortMvtPhonetics(unittest.TestCase):
    """Verify R2 Spanish phonetic normalizer transformations and brand protection."""

    def test_mandatory_r2_terms_normalization(self) -> None:
        cases = [
            ("trader", "tréider"),
            ("traders", "tréiders"),
            ("trading", "tréiding"),
            ("drawdown", "dróudaun"),
            ("stop loss", "stóp-los"),
            ("stop-loss", "stóp-los"),
            ("take profit", "téik-prófit"),
            ("take-profit", "téik-prófit"),
            ("backtesting", "bák-tésting"),
            ("back-testing", "bák-tésting"),
            ("profit split", "prófit-split"),
            ("profit-split", "prófit-split"),
            ("payout", "péiaut"),
            ("payouts", "péiauts"),
            ("dashboard", "dáshbord"),
            ("Win Rate", "uín reit"),
            ("Profit Factor", "prófit fáktor"),
            ("setups", "sétaps"),
            ("setup", "sétap"),
        ]
        for raw, expected in cases:
            with self.subTest(raw=raw):
                self.assertEqual(to_phonetic_spanish_short(raw), expected)

    def test_brand_and_domain_protection(self) -> None:
        self.assertEqual(to_phonetic_spanish_short("AsTrade"), "As Trade")
        self.assertNotIn("Tréid", to_phonetic_spanish_short("AsTrade"))
        self.assertEqual(
            to_phonetic_spanish_short("Entra en astradehub.com hoy"),
            "Entra en As Trade jób punto com hoy",
        )
        self.assertEqual(
            to_phonetic_spanish_short("As Tréid para traders"),
            "As Trade para tréiders",
        )

    def test_compound_sentence_passes_validator(self) -> None:
        raw = (
            "AsTrade protege al trader en su trading: Stop-Loss, Take-Profit, Drawdown, "
            "Win Rate, Profit Factor, setups en tu Dashboard, Backtesting, "
            "Profit Split y Payout en astradehub.com con 20% OFF y $0 hoy."
        )
        normalized = to_phonetic_spanish_short(raw)
        validate_es_tts_phonetics(normalized)
        for token in MANDATORY_R2_TOKENS:
            self.assertIn(token, normalized)
        self.assertIn("As Trade", normalized)
        self.assertIn("As Trade jób punto com", normalized)
        self.assertIn("uín reit", normalized)
        self.assertIn("prófit fáktor", normalized)
        self.assertIn("sétaps", normalized)


class TestPreTtsLeakValidator(unittest.TestCase):
    """Verify zero false positives on valid R2 tokens and 100% rejection of leaks."""

    def test_valid_r2_tokens_have_zero_false_positives(self) -> None:
        valid_samples = [
            "El tréider cuida su dróudaun con stóp-los y téik-prófit.",
            "Muchos tréiders mejoran su tréiding en bák-tésting.",
            "Calcula tu prófit-split y cada péiaut desde el dáshbord.",
            "Entra a As Trade y visita As Trade jób punto com.",
            "As-Treid muestra tu uín reit, prófit fáktor y sétaps.",
        ]
        for sample in valid_samples:
            with self.subTest(sample=sample):
                validate_es_tts_phonetics(sample)

    def test_forbidden_anglicisms_and_misspellings_raise(self) -> None:
        bad_samples = [
            "El trader perdió.",
            "Muchos traders fallan.",
            "Tu trading mejora.",
            "Sin control de drawdown.",
            "Usa stop loss siempre.",
            "Usa stop-loss siempre.",
            "Usa stóp los siempre.",
            "Usa estóp los siempre.",
            "Fija tu take profit.",
            "Fija tu take-profit.",
            "Fija tu téik prófit.",
            "Haz backtesting hoy.",
            "Haz back-testing hoy.",
            "Haz baktésting hoy.",
            "Simula tu profit split.",
            "Simula tu prófit split.",
            "Recibe tu payout.",
            "Recibe tus payouts.",
            "Abre el dashboard.",
            "Prueba As Tréid hoy.",
            "Prueba AsTrade hoy.",
            "Visita astradehub.com ahora.",
            "Mejora tu win rate.",
            "Sube tu profit factor.",
            "Guarda cada setup.",
            "Guarda tus setups.",
            "Reglas de prop firm.",
            "Cuida el daily dd y max dd.",
            "Otra vez new account.",
            "El market te golpea.",
            "Veinte por ciento OFF.",
            "Cerró un trade ganador.",
            "Cerró tres trades hoy.",
            "",
        ]
        for bad in bad_samples:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    validate_es_tts_phonetics(bad)


class TestWhiteLabelValidator(unittest.TestCase):
    """Verify banned third-party prop firm names are rejected."""

    def test_rejects_banned_prop_firms(self) -> None:
        banned = [
            "FTMO",
            "FundedNext",
            "MyForexFunds",
            "The Funded Trader",
            "Topstep",
            "Apex",
            "Funding Pips",
            "E8 Funding",
            "Compatible con funded next y top step",
        ]
        for text in banned:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    validate_white_label(text)
                with self.assertRaises(ValueError):
                    validate_es_tts_phonetics(f"El tréider usa {text}.")

    def test_allows_white_label_copy(self) -> None:
        validate_white_label("Evaluación 100K · Reglas de Fondeo · Prop Rules")


class TestManifestSchemaValidator(unittest.TestCase):
    """Verify manifest schema validator catches timing, cue, and leak defects."""

    def _build_valid_manifest(self, root: Path) -> Dict[str, Any]:
        audio_dir = root / "scratch/short_market_vs_trader/audio"
        sfx_dir = root / "scratch/short_market_vs_trader/sfx"
        audio_dir.mkdir(parents=True, exist_ok=True)
        sfx_dir.mkdir(parents=True, exist_ok=True)
        (audio_dir / "voice_es.mp3").write_bytes(b"ID3dummy-es")
        (audio_dir / "voice_en.mp3").write_bytes(b"ID3dummy-en")
        sfx_rel = "scratch/short_market_vs_trader/sfx/impactPunch_heavy_000.ogg"
        (root / sfx_rel).write_bytes(b"OggSdummy")

        es_scripts = [
            ("¿El mercado noqueó al trader?", "¿El mercado noqueó al tréider?"),
            ("Entra con AsTrade.", "Entra con As Trade."),
            ("Controla tu Drawdown.", "Controla tu dróudaun."),
            ("Usa Stop Loss y Take Profit.", "Usa stóp-los y téik-prófit."),
            ("Tu Dashboard y Win Rate.", "Tu dáshbord y uín reit."),
            (
                "Backtesting, trading, Profit Split y Payout.",
                "bák-tésting, tréiding, prófit-split y péiaut.",
            ),
            ("Ve a astradehub.com.", "Ve a As Trade jób punto com."),
        ]
        en_scripts = [
            ("Market knocked out the trader?", "Market knocked out the trader?"),
            ("Enter with AsTrade.", "Enter with AsTrade."),
            ("Control your Drawdown.", "Control your Drawdown."),
            ("Use Stop Loss and Take Profit.", "Use Stop Loss and Take Profit."),
            ("Your Dashboard and Win Rate.", "Your Dashboard and Win Rate."),
            (
                "Backtesting, trading, Profit Split and Payout.",
                "Backtesting, trading, Profit Split and Payout.",
            ),
            ("Go to astradehub.com.", "Go to astradehub.com."),
        ]

        manifest: Dict[str, Any] = {}
        for lang, scripts in (("es", es_scripts), ("en", en_scripts)):
            scenes = []
            cursor = 0.0
            for idx, scene_id in enumerate(REQUIRED_SCENE_IDS):
                dur = 4.5 if idx < 6 else 5.0
                start_sec = round(cursor, 3)
                end_sec = round(cursor + dur, 3)
                disp, tts = scripts[idx]
                words = disp.split()
                s_ms = round(start_sec * 1000)
                e_ms = round(end_sec * 1000)
                step = (e_ms - s_ms) // len(words)
                cues = []
                for w_idx, w in enumerate(words):
                    cs = s_ms + w_idx * step
                    ce = (s_ms + (w_idx + 1) * step) if w_idx < len(words) - 1 else e_ms
                    cues.append({"word": w, "start_ms": cs, "end_ms": ce})
                scenes.append(
                    {
                        "id": scene_id,
                        "start_sec": start_sec,
                        "end_sec": end_sec,
                        "duration_sec": dur,
                        "display_text": disp,
                        "tts_input_text": tts,
                        "cues": cues,
                    }
                )
                cursor = end_sec

            manifest[lang] = {
                "voice": EXPECTED_VOICES[lang],
                "audio_file": f"scratch/short_market_vs_trader/audio/voice_{lang}.mp3",
                "duration_sec": round(cursor, 3),
                "scenes": scenes,
                "sfx_events": [
                    {
                        "id": "punch_1",
                        "file": sfx_rel,
                        "at_sec": 0.5,
                        "gain_db": 2.0,
                        "scene_id": "hook_beatdown",
                    }
                ],
            }
        return manifest

    def test_valid_manifest_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = self._build_valid_manifest(root)
            validate_manifest_schema(manifest, root)

    def test_rejects_non_contiguous_scene(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = self._build_valid_manifest(root)
            manifest["es"]["scenes"][1]["start_sec"] = 4.9
            manifest["es"]["scenes"][1]["duration_sec"] = 4.1
            with self.assertRaises(ValueError):
                validate_manifest_schema(manifest, root)

    def test_rejects_phonetic_leak_in_display_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = self._build_valid_manifest(root)
            manifest["es"]["scenes"][0]["display_text"] = "¿El mercado noqueó al tréider?"
            with self.assertRaises(ValueError):
                validate_manifest_schema(manifest, root)

    def test_rejects_overlapping_cues(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = self._build_valid_manifest(root)
            cues = manifest["en"]["scenes"][0]["cues"]
            cues[1]["start_ms"] = cues[0]["end_ms"] - 50
            with self.assertRaises(ValueError):
                validate_manifest_schema(manifest, root)


if __name__ == "__main__":
    unittest.main(verbosity=2)
